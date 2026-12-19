from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from . import security
from .arithmetic import SESSION_SIZE, TOPICS, Answers, answer_of, find_unit, stage_facts, time_limits, units
from .database import get_db
from .deps import owned_child
from .models import ArithmeticAnswer, ArithmeticAttempt, Child, LoginSession
from .schemas import ArithmeticAttemptIn, ArithmeticAttemptOut, ArithmeticSaved

router = APIRouter(prefix="/api/children/{child_id}/arithmetic")


def _rows(db: Session, child: Child, topic: str) -> list[tuple]:
    """Semua jawaban satu topik: (a, b, jawaban, milidetik, bentuk, tahap, bagian), urut dari yang paling lama."""
    return db.execute(
        select(
            ArithmeticAnswer.a,
            ArithmeticAnswer.b,
            ArithmeticAnswer.answer,
            ArithmeticAnswer.duration_ms,
            ArithmeticAnswer.form,
            ArithmeticAttempt.stage,
            ArithmeticAttempt.section,
        )
        .join(ArithmeticAttempt, ArithmeticAnswer.attempt_id == ArithmeticAttempt.id)
        .where(ArithmeticAttempt.child_id == child.id, ArithmeticAttempt.topic == topic)
        .order_by(ArithmeticAnswer.id)
    ).all()


def _answers(db: Session, child: Child, topic: str) -> Answers:
    """Semua jawaban satu topik, untuk soal yang sering salah, pola kesalahan, dan potensi."""
    return Answers(topic, time_limits(child.arithmetic_time_limits), (r[:5] for r in _rows(db, child, topic)))


def _unit_answers(rows: list[tuple], limits: dict[str, int], topic: str, unit: dict) -> Answers:
    """Jawaban satu tahap atau satu bagiannya saja: tiap bagian dikuasai sendiri-sendiri."""
    own = (r[:5] for r in rows if r[5] == unit["number"] and r[6] == unit["section"])
    return Answers(topic, limits, own, unit["extra_seconds"])


def _topic_progress(db: Session, child: Child, topic: str) -> dict:
    rows = _rows(db, child, topic)
    limits = time_limits(child.arithmetic_time_limits)
    everything = Answers(topic, limits, (r[:5] for r in rows))
    counts = {
        (stage, section, kind): (count, best, passed)
        for stage, section, kind, count, best, passed in db.execute(
            select(
                ArithmeticAttempt.stage,
                ArithmeticAttempt.section,
                ArithmeticAttempt.kind,
                func.count(),
                func.max(ArithmeticAttempt.score),
                func.bool_or(ArithmeticAttempt.passed),
            )
            .where(ArithmeticAttempt.child_id == child.id, ArithmeticAttempt.topic == topic)
            .group_by(ArithmeticAttempt.stage, ArithmeticAttempt.section, ArithmeticAttempt.kind)
        )
    }
    stages = []
    unlocked = True
    for stage in TOPICS[topic]["stages"]:
        number = stage["number"]
        # Ujian dari sebelum tahap ini dibagi menjadi beberapa bagian.
        old_pass = bool(stage["sections"]) and counts.get((number, 0, "ujian"), (0, None, False))[2]
        parts = []
        open_ = unlocked
        for unit in units(stage):
            answers = _unit_answers(rows, limits, topic, unit)
            facts = stage_facts(topic, unit)
            practice_count = counts.get((number, unit["section"], "latihan"), (0, None, False))[0]
            exam_count, exam_best, passed = counts.get((number, unit["section"], "ujian"), (0, None, False))
            unfinished = answers.unfinished(facts)
            parts.append(
                {
                    "number": number,
                    "section": unit["section"],
                    "title": unit["title"],
                    "example": facts[len(facts) // 2],
                    "form": unit["forms"][0],
                    "status": "lulus" if passed else "terbuka" if open_ else "terkunci",
                    "total": len(facts),
                    "mastered": sum(map(answers.is_mastered, facts)),
                    "untried": sum(f not in answers.recent for f in facts),
                    "unfinished": unfinished,
                    "slowest": answers.slowest(facts),
                    "slow_ms": answers.limit_ms[facts[0]],
                    "practice_count": practice_count,
                    "exam_count": exam_count,
                    "exam_best": exam_best,
                    # Ujian terbuka setelah berlatih dan tidak ada lagi soal yang jawaban terakhirnya salah atau lama.
                    "can_exam": open_ and practice_count > 0 and not unfinished,
                }
            )
            open_ = unlocked and (passed or old_pass)
        if not stage["sections"]:
            stages.append({**parts[0], "sections": None})
            unlocked = parts[0]["status"] == "lulus"
            continue
        passed = parts[-1]["status"] == "lulus" or old_pass
        bests = [p["exam_best"] for p in parts if p["exam_best"] is not None]
        facts = stage_facts(topic, stage)
        stages.append(
            {
                "number": number,
                "section": None,
                "title": stage["title"],
                "example": facts[len(facts) // 2],
                "form": "hasil",
                "status": "lulus" if passed else "terbuka" if unlocked else "terkunci",
                "total": sum(p["total"] for p in parts),
                "mastered": sum(p["mastered"] for p in parts),
                "untried": sum(p["untried"] for p in parts),
                "unfinished": [{**u, "section": p["section"]} for p in parts for u in p["unfinished"]],
                "slowest": everything.slowest(facts),
                "slow_ms": 1000 * limits[str(number)],
                "practice_count": sum(p["practice_count"] for p in parts),
                "exam_count": sum(p["exam_count"] for p in parts),
                "exam_best": max(bests) if bests else None,
                "can_exam": False,  # ujiannya per bagian
                "sections": parts,
            }
        )
        unlocked = passed
    return {
        "id": topic,
        "title": TOPICS[topic]["title"],
        "stages": stages,
        "mistakes": everything.mistakes(),
        "patterns": everything.patterns(),
    }


def _unit_state(progress: dict, number: int, section: int) -> dict:
    stage = progress["stages"][number - 1]
    return stage if not stage["sections"] else next(p for p in stage["sections"] if p["section"] == section)


def _open_unit(db: Session, child: Child, topic: str, number: int, section: int, kind: str) -> dict:
    unit = find_unit(topic, number, section)
    if not unit:
        raise HTTPException(404, "Tahap tidak ditemukan.")
    state = _unit_state(_topic_progress(db, child, topic), number, section)
    if state["status"] == "terkunci":
        before = f"bagian {section - 1}" if section > 1 else f"tahap {number - 1}"
        raise HTTPException(409, f"Terbuka setelah lulus ujian {before}.")
    if kind == "ujian" and not state["can_exam"]:
        raise HTTPException(409, "Ujian terbuka setelah latihan, dan semua soalnya sudah dijawab benar dan tidak melewati batas waktu.")
    return unit


def _following(progress: dict, number: int, section: int) -> dict | None:
    """Tahap atau bagian sesudah yang ini, bila sudah terbuka."""
    flat = [
        unit for stage in progress["stages"] for unit in (stage["sections"] or [stage])
    ]
    index = next(i for i, u in enumerate(flat) if u["number"] == number and u["section"] == section)
    nxt = flat[index + 1] if index + 1 < len(flat) else None
    return {"stage": nxt["number"], "section": nxt["section"]} if nxt and nxt["status"] != "terkunci" else None


def _title(topic: str, unit: dict) -> str:
    base = f"{TOPICS[topic]['title']} tahap {unit['number']}"
    return f"{base} bagian {unit['section']}: {unit['title']}" if unit["section"] else base


@router.get("")
def progress(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Semua tahap aritmatika, soal yang masih salah, yang sering salah, dan pola kesalahannya."""
    return {"topics": [_topic_progress(db, child, topic) for topic in TOPICS]}


@router.get("/{topic}/{number}/questions")
def questions(
    topic: str,
    number: int,
    kind: Literal["latihan", "ujian"],
    section: int = 0,
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
):
    unit = _open_unit(db, child, topic, number, section, kind)
    limits = time_limits(child.arithmetic_time_limits)
    return {
        "title": _title(topic, unit),
        "items": _unit_answers(_rows(db, child, topic), limits, topic, unit).pick(unit, kind),
        "slow_ms": 1000 * (limits[str(number)] + unit["extra_seconds"]),
    }


@router.post("/attempts", response_model=ArithmeticSaved, status_code=201)
def save_attempt(
    data: ArithmeticAttemptIn,
    child: Child = Depends(owned_child),
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
):
    unit = _open_unit(db, child, data.topic, data.stage, data.section, data.kind)
    limit_ms = 1000 * (time_limits(child.arithmetic_time_limits)[str(data.stage)] + unit["extra_seconds"])
    first: dict[tuple[int, int], bool] = {}
    last: dict[tuple[int, int], bool] = {}
    for i in data.items:
        right = i.answer == answer_of(data.topic, i.a, i.b, i.form)
        first.setdefault((i.a, i.b), right)
        # Seperti membaca: waktu menentukan lulusnya latihan, tetapi tidak menggagalkan ujian.
        last[i.a, i.b] = right and (data.kind == "ujian" or i.duration_ms <= limit_ms)
    if not set(first) <= set(stage_facts(data.topic, unit)) or any(i.form not in unit["forms"] for i in data.items):
        raise HTTPException(422, "Soal yang dijawab tidak sesuai dengan tahap ini.")
    if data.kind == "ujian" and not len(first) == len(data.items) == SESSION_SIZE:
        raise HTTPException(422, "Semua soal ujian harus dijawab satu kali.")

    attempt = ArithmeticAttempt(
        child_id=child.id,
        login_session_id=session.id,
        topic=data.topic,
        stage=data.stage,
        section=data.section,
        kind=data.kind,
        score=100 * sum(first.values()) // len(first),  # dari jawaban pertama
        # Ujian harus benar semua. Latihan boleh salah atau lama, asal jawaban terakhirnya bersih.
        passed=len(last) >= SESSION_SIZE and all(last.values()),
        items=[ArithmeticAnswer(**i.model_dump()) for i in data.items],
    )
    db.add(attempt)
    db.commit()

    progress = _topic_progress(db, child, data.topic)
    following = _following(progress, data.stage, data.section)
    return {
        "attempt": attempt,
        "can_exam": _unit_state(progress, data.stage, data.section)["can_exam"],
        "next": following,
        "next_stage": following["stage"] if following and following["stage"] != data.stage else None,
    }


@router.get("/attempts", response_model=list[ArithmeticAttemptOut])
def history(
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
    topic: str | None = None,
    before: int | None = Query(default=None, description="Ambil riwayat dengan id lebih kecil"),
    limit: int = Query(default=30, ge=1, le=100),
):
    query = (
        select(ArithmeticAttempt)
        .where(ArithmeticAttempt.child_id == child.id)
        .options(selectinload(ArithmeticAttempt.items))
        .order_by(ArithmeticAttempt.id.desc())
        .limit(limit)
    )
    if topic is not None:
        query = query.where(ArithmeticAttempt.topic == topic)
    if before is not None:
        query = query.where(ArithmeticAttempt.id < before)
    return db.scalars(query).all()
