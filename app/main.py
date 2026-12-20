from collections import deque
from collections.abc import Iterable
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from itertools import zip_longest

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import Row, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from . import arithmetic_api, calendar_api, family_api, games_api, school_api, security
from .arithmetic import STAGE_COUNT as ARITHMETIC_STAGE_COUNT
from .arithmetic import completes_stage as completes_arithmetic_stage
from .arithmetic import time_limits as arithmetic_time_limits
from .curriculum import (
    DEFAULT_TIME_LIMITS,
    PASS_SCORE,
    READY_PERCENT,
    STAGE_BY_NUMBER,
    STAGES,
    WARM_UP_FROM,
    load_bank,
    pick_affix_warm_up,
    pick_exam_items,
    pick_warm_up,
    stage_items,
    stage_parts,
)
from .database import SessionLocal, get_db, warm_up_pool
from .deps import owned_child
from .evaluation import RECENT_READINGS, Evaluation, overlap, reading_times, split_parts
from .migrate import migrate
from .potential import build_potential
from .report import Reading, build_report
from .arithmetic import TOPICS as ARITHMETIC_TOPICS
from .school import GRADES as SCHOOL_GRADES
from .school import skill_report as school_skill_report
from .models import ArithmeticAttempt, Attempt, AttemptItem, Child, FamilyGame, GameResult, LoginSession, SchoolAttempt, User
from .school import UNIT_COUNT as SCHOOL_UNIT_COUNT
from .school_curriculum import curriculum as school_curriculum
from .schemas import AttemptIn, AttemptOut, ChildIn, ChildPatch, ItemResult, LoginIn, RegisterIn, UserOut

POINTS = {"lancar": 1.0, "ragu": 0.5, "belum": 0.0}
PRE_EXAM_LESSON = "pra-ujian"  # semua isinya harus beres sebelum ujian terbuka


@asynccontextmanager
async def lifespan(_: FastAPI):
    migrate()
    with SessionLocal() as db:
        load_bank(db)
    warm_up_pool()
    yield


app = FastAPI(title="Portal Belajar", lifespan=lifespan)
app.include_router(arithmetic_api.router)
app.include_router(school_api.router)
app.include_router(games_api.router)
app.include_router(family_api.router)
app.include_router(calendar_api.router)


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    message = "Data yang dikirim tidak valid."
    if first["type"] == "value_error":
        message = str(first["ctx"]["error"])
    return JSONResponse({"detail": message}, status_code=422)


@app.get("/api/school/curriculum")
def get_school_curriculum():
    """Dasar pelajaran kelas 1-3: aturan, capaian pembelajaran, dan buku. Bukan data pribadi."""
    return school_curriculum()


# ---------- Akun ----------


def _set_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        security.COOKIE_NAME,
        token,
        max_age=security.SESSION_DAYS * 86400,
        httponly=True,
        samesite="lax",
        secure=security.COOKIE_SECURE,
    )


@app.post("/api/auth/register", response_model=UserOut, status_code=201)
def register(data: RegisterIn, response: Response, db: Session = Depends(get_db)):
    user = User(email=data.email, password_hash=security.hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email ini sudah terdaftar. Silakan masuk.")
    _set_cookie(response, security.create_session(db, user))
    return user


@app.post("/api/auth/login", response_model=UserOut)
def login(data: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    email = data.email.strip().lower().replace("\x00", "")
    key = f"{request.client.host if request.client else ''}|{email}"
    security.check_login_limit(key)
    user = db.scalar(select(User).where(User.email == email))
    valid = security.verify_password(
        data.password, user.password_hash if user else security.DUMMY_HASH
    )
    if not user or not valid:
        security.record_login_failure(key)
        raise HTTPException(401, "Email atau password salah.")
    security.clear_login_failures(key)
    _set_cookie(response, security.create_session(db, user))
    return user


@app.post("/api/auth/logout", status_code=204)
def logout(
    response: Response,
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
):
    # Baris login disimpan sebagai riwayat; tokennya saja yang dimatikan.
    session.expires_at = datetime.now(timezone.utc)
    db.commit()
    response.delete_cookie(security.COOKIE_NAME)


@app.get("/api/auth/me", response_model=UserOut)
def me(session: LoginSession = Depends(security.current_session), db: Session = Depends(get_db)):
    return db.get(User, session.user_id)


# ---------- Materi ----------


@app.get("/api/curriculum")
def curriculum(_: LoginSession = Depends(security.current_session)):
    return {"pass_score": PASS_SCORE, "warm_up_from": WARM_UP_FROM, "stages": STAGES}


# ---------- Anak ----------


def _passed_stages(db: Session, child_ids: list[int]) -> dict[int, set[int]]:
    passed: dict[int, set[int]] = {cid: set() for cid in child_ids}
    rows = db.execute(
        select(Attempt.child_id, Attempt.stage)
        .where(Attempt.child_id.in_(child_ids), Attempt.kind == "ujian", Attempt.passed)
        .distinct()
    )
    for child_id, stage in rows:
        passed[child_id].add(stage)
    return passed


def _is_unlocked(stage: int, passed: set[int]) -> bool:
    return stage == 1 or stage in passed or stage - 1 in passed


def _time_limits(child: Child) -> dict[str, int]:
    return {**DEFAULT_TIME_LIMITS, **(child.time_limits or {})}


def _limit_ms(child: Child, stage: dict) -> int:
    return 1000 * _time_limits(child)[stage["kind"]]


def _profile(child: Child) -> dict:
    return {
        "id": child.id,
        "name": child.name,
        "birth_month": child.birth_month and child.birth_month.strftime("%Y-%m"),
        "gender": child.gender,
        "time_limits": _time_limits(child),
        "arithmetic_time_limits": arithmetic_time_limits(child.arithmetic_time_limits),
    }


def _child_summary(
    child: Child, passed: set[int], last: datetime | None, arithmetic_passed: int = 0, school_passed: int = 0
) -> dict:
    current = next((s["number"] for s in STAGES if s["number"] not in passed), None)
    return {
        **_profile(child),
        "current_stage": current,  # null = semua tahap lulus
        "passed_count": len(passed),
        "arithmetic_passed": arithmetic_passed,
        "arithmetic_total": ARITHMETIC_STAGE_COUNT,
        "school_passed": school_passed,
        "school_total": SCHOOL_UNIT_COUNT,
        "last_activity": last,
    }


@app.get("/api/children")
def list_children(
    session: LoginSession = Depends(security.current_session), db: Session = Depends(get_db)
):
    children = db.scalars(
        select(Child).where(Child.user_id == session.user_id).order_by(Child.id)
    ).all()
    ids = [c.id for c in children]
    passed = _passed_stages(db, ids)
    last: dict[int, datetime] = {}
    for table in (Attempt, ArithmeticAttempt, SchoolAttempt, GameResult, FamilyGame):
        for child_id, when in db.execute(
            select(table.child_id, func.max(table.created_at))
            .where(table.child_id.in_(ids))
            .group_by(table.child_id)
        ):
            last[child_id] = max(when, last.get(child_id, when))
    # Tahap yang dibagi baru lulus setelah ujian bagian terakhirnya lulus.
    passed_arithmetic = {
        (child_id, topic, stage)
        for child_id, topic, stage, section in db.execute(
            select(ArithmeticAttempt.child_id, ArithmeticAttempt.topic, ArithmeticAttempt.stage, ArithmeticAttempt.section)
            .where(ArithmeticAttempt.child_id.in_(ids), ArithmeticAttempt.kind == "ujian", ArithmeticAttempt.passed)
            .distinct()
        )
        if completes_arithmetic_stage(topic, stage, section)
    }
    arithmetic: dict[int, int] = {}
    for child_id, _, _ in passed_arithmetic:
        arithmetic[child_id] = arithmetic.get(child_id, 0) + 1
    school: dict[int, int] = {}
    for (child_id, _, _), count in school_api.passed_units(db, ids).items():
        school[child_id] = school.get(child_id, 0) + count
    return [
        _child_summary(c, passed[c.id], last.get(c.id), arithmetic.get(c.id, 0), school.get(c.id, 0)) for c in children
    ]


@app.post("/api/children", status_code=201)
def add_child(
    data: ChildIn,
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
):
    child = Child(user_id=session.user_id, **data.model_dump())
    db.add(child)
    db.commit()
    return _child_summary(child, set(), None)


@app.patch("/api/children/{child_id}")
def update_child(
    data: ChildPatch, child: Child = Depends(owned_child), db: Session = Depends(get_db)
):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(child, field, value)
    db.commit()
    return _profile(child)


@app.delete("/api/children/{child_id}", status_code=204)
def delete_child(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    db.delete(child)
    db.commit()


# ---------- Belajar ----------


def _recent_readings(db: Session, child: Child) -> dict[int, dict[str, deque[Row]]]:
    """Beberapa bacaan terakhir tiap materi, per tahap. Yang terbaru di ujung kanan."""
    rows = db.execute(
        select(
            Attempt.stage,
            AttemptItem.text,
            AttemptItem.result,
            AttemptItem.repeats,
            AttemptItem.duration_ms,
        )
        .join(AttemptItem, AttemptItem.attempt_id == Attempt.id)
        .where(Attempt.child_id == child.id)
        .order_by(AttemptItem.id)
    )
    readings: dict[int, dict[str, deque[Row]]] = {}
    for row in rows:
        recent = readings.setdefault(row.stage, {}).setdefault(row.text, deque(maxlen=RECENT_READINGS))
        recent.append(row)
    return readings


def _slow_ms(readings: Iterable[Row], limit_ms: int) -> int:
    """Waktu terlama bila melewati batas, selain itu 0."""
    duration = max((r.duration_ms or 0 for r in readings), default=0)
    return duration if duration > limit_ms else 0


def _is_hard(reading: Row | ItemResult, limit_ms: int) -> bool:
    """Belum beres. Harus sama dengan needsAgain di FE/src/pages/Session.jsx."""
    return bool(
        reading.result != "lancar" or any(reading.repeats or ()) or _slow_ms([reading], limit_ms)
    )


def _pre_exam(latest: Iterable[Row], limit_ms: int) -> list[dict]:
    """Materi yang bacaan terakhirnya belum lancar, diulang, atau lama; yang terlama lebih dulu.

    Daftar kosong berarti pra ujian lulus.
    """
    hard = [r for r in latest if _is_hard(r, limit_ms)]
    hard.sort(key=lambda r: (r.duration_ms or 0, sum(r.repeats or ())), reverse=True)
    return [
        {"text": r.text, "result": r.result, "repeats": r.repeats, "duration_ms": r.duration_ms}
        for r in hard
    ]


def _pre_exam_again(recent: dict[str, deque[Row]], limit_ms: int, size: int) -> list[str]:
    """Isi pra ujian bila orang tua mengulangnya setelah lulus.

    Materi yang belakangan ini sempat bermasalah; bila tidak ada, semua yang pernah dilatih.
    """
    again = {t: r for t, r in recent.items() if any(_is_hard(x, limit_ms) for x in r)} or recent
    longest = {t: max(x.duration_ms or 0 for x in r) for t, r in again.items()}
    return sorted(longest, key=longest.get, reverse=True)[:size]


def _evaluate(db: Session, child: Child) -> Evaluation:
    return Evaluation(
        db.execute(
            select(Attempt.stage, AttemptItem.text, AttemptItem.repeats)
            .join(AttemptItem, AttemptItem.attempt_id == Attempt.id)
            .where(Attempt.child_id == child.id, AttemptItem.repeats.is_not(None))
            .order_by(AttemptItem.id)
        )
    )


@app.get("/api/children/{child_id}/evaluation")
def evaluation(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Bagian yang paling sering diulang, sebagai bahan evaluasi orang tua."""
    return _evaluate(db, child).report()


def _durations(db: Session, child: Child) -> Iterable[tuple[str, str, int]]:
    rows = db.execute(
        select(Attempt.stage, AttemptItem.text, AttemptItem.duration_ms)
        .join(AttemptItem, AttemptItem.attempt_id == Attempt.id)
        .where(Attempt.child_id == child.id, AttemptItem.duration_ms.is_not(None))
        .order_by(AttemptItem.id)
    )
    return ((STAGE_BY_NUMBER[stage]["kind"], text, ms) for stage, text, ms in rows)


@app.get("/api/children/{child_id}/report")
def skill_report(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Rapor kemampuan membaca: kelebihan, yang perlu difokuskan, dan arah perkembangannya."""
    return _skill_report(db, child)


@app.get("/api/children/{child_id}/potential")
def potential(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Potensi linguistik dan logika anak, kekurangannya, dan irisan keduanya."""
    readings = (
        (row.result, row.repeats, row.duration_ms, _limit_ms(child, STAGE_BY_NUMBER[stage]))
        for stage, texts in _recent_readings(db, child).items()
        for recent in texts.values()
        for row in recent
    )
    arithmetic = {topic: arithmetic_api._answers(db, child, topic) for topic in ARITHMETIC_TOPICS}
    marks = school_api.answer_marks(db, child)
    school = {
        (grade, subject): school_skill_report(marks.get((grade, subject), []))
        for grade, subjects in SCHOOL_GRADES.items()
        for subject in subjects
    }
    games = db.execute(
        select(GameResult.game, GameResult.level, GameResult.blocks, GameResult.par, GameResult.mistakes)
        .where(GameResult.child_id == child.id)
        .order_by(GameResult.id)
    )
    games = list(games)
    family = list(db.scalars(select(FamilyGame).where(FamilyGame.child_id == child.id).order_by(FamilyGame.id)))
    activities = sorted(
        [("membaca", (stage, lesson), at, passed) for stage, lesson, at, passed in db.execute(
            select(Attempt.stage, Attempt.lesson, Attempt.created_at, Attempt.passed).where(Attempt.child_id == child.id))]
        + [("aritmatika", (topic, stage, section), at, passed) for topic, stage, section, at, passed in db.execute(
            select(ArithmeticAttempt.topic, ArithmeticAttempt.stage, ArithmeticAttempt.section, ArithmeticAttempt.created_at,
                   ArithmeticAttempt.passed).where(ArithmeticAttempt.child_id == child.id))]
        + [("kelas", (grade, subject, kind, number), at, passed) for grade, subject, kind, number, at, passed in db.execute(
            select(SchoolAttempt.grade, SchoolAttempt.subject, SchoolAttempt.kind, SchoolAttempt.number, SchoolAttempt.created_at,
                   SchoolAttempt.passed).where(SchoolAttempt.child_id == child.id))]
        + [("permainan", (game, level), at, stars == 3) for game, level, at, stars in db.execute(
            select(GameResult.game, GameResult.level, GameResult.created_at, GameResult.stars).where(GameResult.child_id == child.id))]
        + [("permainan", (f.game, f.opponent, f.level), f.created_at, f.rank == 1) for f in family],
        key=lambda a: a[2],
    )
    # Hari dihitung menurut waktu Indonesia bagian barat, bukan UTC.
    wib = timezone(timedelta(hours=7))
    activities = [(area, unit, at.astimezone(wib), passed) for area, unit, at, passed in activities]
    return build_potential(
        readings, _skill_report(db, child), arithmetic, school, games, activities, datetime.now(wib).date(),
        family=[family_api.row(f) for f in family],
        focus=db.execute(
            select(GameResult.level, GameResult.blocks, GameResult.par, GameResult.detail)
            .where(GameResult.child_id == child.id, GameResult.game == "fokus")
            .order_by(GameResult.id)
        ).all(),
    )


def _skill_report(db: Session, child: Child) -> dict:
    rows = db.execute(
        select(
            Attempt.stage, Attempt.created_at, AttemptItem.text, AttemptItem.repeats, AttemptItem.checks
        )
        .join(AttemptItem, AttemptItem.attempt_id == Attempt.id)
        .where(Attempt.child_id == child.id, AttemptItem.checks.is_not(None))
        .order_by(AttemptItem.id)
    )
    readings = (
        Reading(stage, STAGE_BY_NUMBER[stage]["kind"], created_at, text, repeats, checks)
        for stage, created_at, text, repeats, checks in rows
    )
    return build_report(readings, _time_limits(child), datetime.now(timezone.utc))


@app.get("/api/children/{child_id}/reading-times")
def times(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Huruf, suku kata, kata, dan kalimat yang paling lama dibaca."""
    return reading_times(_durations(db, child))


@app.get("/api/children/{child_id}/overlap")
def repeated_and_slow(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Materi yang sering diulang dan sekaligus terlalu lama dibaca."""
    return overlap(
        _evaluate(db, child).report(None), reading_times(_durations(db, child), None), _time_limits(child)
    )


@app.get("/api/children/{child_id}/progress")
def progress(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Status tiap tahap dan penilaian terakhir untuk setiap materi."""
    readings = _recent_readings(db, child)

    counts: dict[tuple[int, str], tuple[int, int | None]] = {
        (stage, kind): (count, best)
        for stage, kind, count, best in db.execute(
            select(Attempt.stage, Attempt.kind, func.count(), func.max(Attempt.score))
            .where(Attempt.child_id == child.id)
            .group_by(Attempt.stage, Attempt.kind)
        )
    }
    passed = _passed_stages(db, [child.id])[child.id]
    passed_lessons: dict[int, set[str]] = {}
    for stage_number, lesson in db.execute(
        select(Attempt.stage, Attempt.lesson)
        .where(Attempt.child_id == child.id, Attempt.kind == "latihan", Attempt.passed)
        .distinct()
    ):
        passed_lessons.setdefault(stage_number, set()).add(lesson)

    stages = []
    for stage in STAGES:
        number = stage["number"]
        items = stage_items(stage)
        recent = {t: r for t, r in readings.get(number, {}).items() if t in items}
        known = {t: r[-1] for t, r in recent.items()}
        mastered = sum(r.result == "lancar" for r in known.values())
        exam_count, exam_best = counts.get((number, "ujian"), (0, None))
        if number in passed:
            status = "lulus"
        elif _is_unlocked(number, passed):
            status = "terbuka"
        else:
            status = "terkunci"
        limit_ms = _limit_ms(child, stage)
        pre_exam = _pre_exam(known.values(), limit_ms)
        stages.append(
            {
                "number": number,
                "status": status,
                "total": len(items),
                "mastered": mastered,
                "ready_for_exam": not pre_exam and mastered * 100 >= len(items) * READY_PERCENT,
                "practice_count": counts.get((number, "latihan"), (0, None))[0],
                "exam_count": exam_count,
                "exam_best": exam_best,
                "passed_lessons": [
                    x["id"] for x in stage["lessons"] if x["id"] in passed_lessons.get(number, ())
                ],
                "results": {t: r.result for t, r in known.items()},
                "slow_ms": limit_ms,
                "pre_exam": pre_exam,
                "pre_exam_again": _pre_exam_again(recent, limit_ms, stage["exam_size"]),
            }
        )
    return {"child": _profile(child), "stages": stages}


def _open_stage(number: int, child: Child, db: Session) -> dict:
    stage = STAGE_BY_NUMBER.get(number)
    if not stage:
        raise HTTPException(404, "Tahap tidak ditemukan.")
    if not _is_unlocked(number, _passed_stages(db, [child.id])[child.id]):
        raise HTTPException(409, f"Tahap {number} terbuka setelah lulus ujian tahap {number - 1}.")
    return stage


def _pre_exam_left(stage: dict, child: Child, db: Session, readings: dict[str, deque[Row]] | None = None) -> int:
    items = set(stage_items(stage))
    if readings is None:
        readings = _recent_readings(db, child).get(stage["number"], {})
    latest = [r[-1] for t, r in readings.items() if t in items]
    return len(_pre_exam(latest, _limit_ms(child, stage)))


def _require_pre_exam(stage: dict, child: Child, db: Session, readings: dict[str, deque[Row]] | None = None) -> None:
    left = _pre_exam_left(stage, child, db, readings)
    if left:
        raise HTTPException(409, f"Ujian terbuka setelah pra ujian lulus. Masih ada {left} materi.")


def _affix_warm_up(stage: dict, lesson: str | None, child: Child, db: Session) -> list[dict]:
    """Pemanasan tahap imbuhan dari soal bagian latihan yang akan dibuka."""
    items = stage_items(stage)
    readings = _recent_readings(db, child).get(stage["number"], {})
    limit_ms = _limit_ms(child, stage)
    hard = {t for t, r in readings.items() if _is_hard(r[-1], limit_ms)}
    if lesson == PRE_EXAM_LESSON:
        items = [t for t in items if t in hard] or items
    elif lesson is not None:
        items = next((x["items"] for x in stage["lessons"] if x["id"] == lesson), None)
        if items is None:
            raise HTTPException(404, "Bagian latihan tidak ditemukan.")
    return pick_affix_warm_up(items, stage_parts(stage), hard)


@app.get("/api/children/{child_id}/warm-up")
def warm_up(
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
    stage: int | None = None,
    lesson: str | None = None,
):
    """Pemanasan sebelum latihan. Tidak ada yang dicatat.

    Tahap imbuhan: contoh kata berimbuhan, lalu kata dasar soal yang akan muncul beserta imbuhannya.
    Tahap lain: huruf dan suku kata yang sering diulang atau lama dibaca.
    """
    if stage is not None and stage_parts(_open_stage(stage, child, db)):
        return {"items": _affix_warm_up(STAGE_BY_NUMBER[stage], lesson, child, db)}
    repeated = _evaluate(db, child).report()
    timed = reading_times(_durations(db, child))
    limits = _time_limits(child)
    hard = {}
    for kind in ("huruf", "suku_kata"):
        often = [r["text"] for r in repeated[kind]]
        slow = [r["text"] for r in timed[kind] if r["average_ms"] > 1000 * limits[kind]]
        # Bergiliran, supaya keduanya terwakili.
        hard[kind] = [text for pair in zip_longest(often, slow) for text in pair if text]
    return {"items": pick_warm_up(hard)}


@app.get("/api/children/{child_id}/stages/{number}/exam")
def exam_questions(number: int, child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Soal ujian, mengutamakan materi yang paling lama dibaca, lalu yang sering diulang atau belum lancar."""
    stage = _open_stage(number, child, db)
    readings = _recent_readings(db, child).get(number, {})
    _require_pre_exam(stage, child, db, readings)
    evaluated = _evaluate(db, child)
    limit_ms = _limit_ms(child, stage)
    priority = {}
    for text in stage_items(stage):
        recent = readings.get(text, ())
        rank = (
            _slow_ms(recent, limit_ms),
            evaluated.exam_priority(number, text, [r.result for r in recent]),
        )
        if any(rank):
            priority[text] = rank
    return {"items": pick_exam_items(stage, priority), "slow_ms": limit_ms}


def _check_marks(item: ItemResult, limit_ms: int) -> None:
    """Tanda tepat harus masuk akal, dan lancar hanya bisa didapat dari tanda tepat.

    Lancar berarti setiap bagian ditandai tepat secara berurutan, tidak ada yang diulang,
    dan semuanya selesai dalam batas waktu. Tidak ada jalan pintas untuk menilai lancar.
    """
    parts = len(split_parts(item.text))
    checks = item.checks
    if checks is not None:
        if len(checks) != parts:
            raise HTTPException(422, "Jumlah tanda tepat tidak sesuai dengan materinya.")
        if any(c is not None and n for c, n in zip(checks, item.repeats or [0] * parts)):
            raise HTTPException(422, "Bagian yang diulang tidak bisa ditandai tepat.")
        marked = [c for c in checks if c is not None]
        if marked != sorted(marked):
            raise HTTPException(422, "Tanda tepat harus berurutan dari kiri ke kanan.")
        if item.duration_ms is not None and any(c > item.duration_ms for c in marked):
            raise HTTPException(422, "Tanda tepat tidak boleh melewati waktu baca.")
    if item.result != "lancar":
        return
    if checks is None or None in checks:
        raise HTTPException(422, "Lancar hanya bisa didapat bila semua bagian ditandai tepat.")
    if item.duration_ms is None or item.duration_ms > limit_ms:
        raise HTTPException(422, "Bacaan yang melewati batas waktu tidak bisa dinilai lancar.")


@app.post("/api/children/{child_id}/attempts", response_model=AttemptOut, status_code=201)
def save_attempt(
    data: AttemptIn,
    child: Child = Depends(owned_child),
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
):
    stage = _open_stage(data.stage, child, db)
    texts = [i.text for i in data.items]
    lesson = data.lesson
    if data.kind == "ujian":
        lesson = None
        allowed = set(stage_items(stage))
        if len(texts) != stage["exam_size"]:
            raise HTTPException(422, "Semua soal ujian harus dinilai.")
        _require_pre_exam(stage, child, db)
    elif lesson == PRE_EXAM_LESSON:
        allowed = set(stage_items(stage))
    else:
        allowed = next((set(x["items"]) for x in stage["lessons"] if x["id"] == lesson), None)
        if allowed is None:
            raise HTTPException(404, "Bagian latihan tidak ditemukan.")
    # Latihan boleh memuat materi yang sama beberapa kali, urut dari bacaan pertama.
    duplicated = data.kind == "ujian" and len(set(texts)) != len(texts)
    if duplicated or not set(texts) <= allowed:
        raise HTTPException(422, "Materi yang dinilai tidak sesuai dengan tahap ini.")

    if any(i.repeats is not None and len(i.repeats) != len(split_parts(i.text)) for i in data.items):
        raise HTTPException(422, "Jumlah pengulangan tidak sesuai dengan materinya.")
    if any(i.result == "lancar" and any(i.repeats or ()) for i in data.items):
        raise HTTPException(422, "Materi yang diulang tidak bisa dinilai lancar.")
    limit_ms = _limit_ms(child, stage)
    for i in data.items:
        _check_marks(i, limit_ms)

    # Nilai memakai bacaan pertama, supaya membaca ulang tidak menutupi kesulitannya.
    first: dict[str, ItemResult] = {}
    for i in data.items:
        first.setdefault(i.text, i)
    exact = 100 * sum(POINTS[i.result] for i in first.values()) / len(first)
    if data.kind == "ujian":
        passed = exact >= PASS_SCORE
    else:
        # Semua materi harus dibaca, dan bacaan terakhirnya harus bersih.
        latest = {i.text: i for i in data.items}
        passed = set(texts) == allowed and not any(_is_hard(i, limit_ms) for i in latest.values())
    attempt = Attempt(
        child_id=child.id,
        login_session_id=session.id,
        stage=data.stage,
        kind=data.kind,
        lesson=lesson,
        score=int(exact),  # dibulatkan ke bawah agar 79,9 tidak tampil sebagai 80
        passed=passed,
        note=data.note,
        items=[AttemptItem(**i.model_dump()) for i in data.items],
    )
    db.add(attempt)
    if lesson == PRE_EXAM_LESSON:
        db.flush()
        attempt.passed = not _pre_exam_left(stage, child, db)
    db.commit()
    return attempt


@app.get("/api/children/{child_id}/attempts", response_model=list[AttemptOut])
def history(
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
    stage: int | None = None,
    before: int | None = Query(default=None, description="Ambil riwayat dengan id lebih kecil"),
    limit: int = Query(default=30, ge=1, le=100),
):
    query = (
        select(Attempt)
        .where(Attempt.child_id == child.id)
        .options(selectinload(Attempt.items))
        .order_by(Attempt.id.desc())
        .limit(limit)
    )
    if stage is not None:
        query = query.where(Attempt.stage == stage)
    if before is not None:
        query = query.where(Attempt.id < before)
    return db.scalars(query).all()

