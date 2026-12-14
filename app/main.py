from collections import deque
from collections.abc import Iterable
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import Row, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from . import security
from .curriculum import (
    DEFAULT_TIME_LIMITS,
    PASS_SCORE,
    READY_PERCENT,
    STAGE_BY_NUMBER,
    STAGES,
    pick_exam_items,
    stage_items,
)
from .database import get_db
from .evaluation import RECENT_READINGS, Evaluation, overlap, reading_times, split_parts
from .migrate import migrate
from .models import Attempt, AttemptItem, Child, LoginSession, User
from .schemas import AttemptIn, AttemptOut, ChildIn, ChildPatch, LoginIn, RegisterIn, UserOut

POINTS = {"lancar": 1.0, "ragu": 0.5, "belum": 0.0}
PRE_EXAM_LESSON = "pra-ujian"  # semua isinya harus beres sebelum ujian terbuka


@asynccontextmanager
async def lifespan(_: FastAPI):
    migrate()
    yield


app = FastAPI(title="Belajar Membaca", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    message = "Data yang dikirim tidak valid."
    if first["type"] == "value_error":
        message = str(first["ctx"]["error"])
    return JSONResponse({"detail": message}, status_code=422)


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
    return {"pass_score": PASS_SCORE, "stages": STAGES}


# ---------- Anak ----------


def owned_child(
    child_id: int,
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
) -> Child:
    child = db.scalar(select(Child).where(Child.id == child_id, Child.user_id == session.user_id))
    if not child:
        raise HTTPException(404, "Data anak tidak ditemukan.")
    return child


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
    }


def _child_summary(child: Child, passed: set[int], last: datetime | None) -> dict:
    current = next((s["number"] for s in STAGES if s["number"] not in passed), None)
    return {
        **_profile(child),
        "current_stage": current,  # null = semua tahap lulus
        "passed_count": len(passed),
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
    last = {
        child_id: when
        for child_id, when in db.execute(
            select(Attempt.child_id, func.max(Attempt.created_at))
            .where(Attempt.child_id.in_(ids))
            .group_by(Attempt.child_id)
        )
    }
    return [_child_summary(c, passed[c.id], last.get(c.id)) for c in children]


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


def _is_hard(reading: Row, limit_ms: int) -> bool:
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


def _require_pre_exam(stage: dict, readings: dict[str, deque[Row]], child: Child) -> None:
    items = set(stage_items(stage))
    latest = [r[-1] for t, r in readings.items() if t in items]
    left = len(_pre_exam(latest, _limit_ms(child, stage)))
    if left:
        raise HTTPException(409, f"Ujian terbuka setelah pra ujian lulus. Masih ada {left} materi.")


@app.get("/api/children/{child_id}/stages/{number}/exam")
def exam_questions(number: int, child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Soal ujian, mengutamakan materi yang paling lama dibaca, lalu yang sering diulang atau belum lancar."""
    stage = _open_stage(number, child, db)
    readings = _recent_readings(db, child).get(number, {})
    _require_pre_exam(stage, readings, child)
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
        _require_pre_exam(stage, _recent_readings(db, child).get(data.stage, {}), child)
    elif lesson == PRE_EXAM_LESSON:
        allowed = set(stage_items(stage))
    else:
        allowed = next((set(x["items"]) for x in stage["lessons"] if x["id"] == lesson), None)
        if allowed is None:
            raise HTTPException(404, "Bagian latihan tidak ditemukan.")
    if len(set(texts)) != len(texts) or not set(texts) <= allowed:
        raise HTTPException(422, "Materi yang dinilai tidak sesuai dengan tahap ini.")

    if any(i.repeats is not None and len(i.repeats) != len(split_parts(i.text)) for i in data.items):
        raise HTTPException(422, "Jumlah pengulangan tidak sesuai dengan materinya.")
    if any(i.result == "lancar" and any(i.repeats or ()) for i in data.items):
        raise HTTPException(422, "Materi yang diulang tidak bisa dinilai lancar.")

    exact = 100 * sum(POINTS[i.result] for i in data.items) / len(data.items)
    attempt = Attempt(
        child_id=child.id,
        login_session_id=session.id,
        stage=data.stage,
        kind=data.kind,
        lesson=lesson,
        score=int(exact),  # dibulatkan ke bawah agar 79,9 tidak tampil sebagai 80
        passed=exact >= PASS_SCORE,
        note=data.note,
        items=[AttemptItem(**i.model_dump()) for i in data.items],
    )
    db.add(attempt)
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
