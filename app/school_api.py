from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from . import security
from .database import get_db
from .deps import owned_child
from .models import Child, LoginSession, SchoolAnswer, SchoolAttempt
from .school import (
    GRADES,
    MAX_MISTAKES,
    PASS_SCORE,
    QUESTION_COUNT,
    SUBJECTS,
    band,
    build_question,
    is_weak,
    pick,
    semester_score,
    semester_units,
    skill_report,
)
from .schemas import SchoolAttemptIn, SchoolAttemptOut, SchoolSaved

router = APIRouter(prefix="/api/children/{child_id}/school")


def passed_units(db: Session, child_ids: list[int]) -> dict[tuple[int, int, str], int]:
    """Banyaknya unit lulus per (anak, kelas, mapel)."""
    units = (
        select(SchoolAttempt.child_id, SchoolAttempt.grade, SchoolAttempt.subject, SchoolAttempt.number)
        .where(SchoolAttempt.child_id.in_(child_ids), SchoolAttempt.kind == "tes", SchoolAttempt.passed)
        .distinct()
        .subquery()
    )
    rows = db.execute(
        select(units.c.child_id, units.c.grade, units.c.subject, func.count()).group_by(
            units.c.child_id, units.c.grade, units.c.subject
        )
    )
    return {(child_id, grade, subject): count for child_id, grade, subject, count in rows}


def _answers(db: Session, child: Child, grade: int, subject: str) -> list[SchoolAnswer]:
    return db.scalars(
        select(SchoolAnswer)
        .join(SchoolAttempt, SchoolAnswer.attempt_id == SchoolAttempt.id)
        .where(SchoolAttempt.child_id == child.id, SchoolAttempt.grade == grade, SchoolAttempt.subject == subject)
        .order_by(SchoolAnswer.id)
    ).all()


def answer_marks(db: Session, child: Child) -> dict[tuple[int, str], list[tuple[int, int, bool]]]:
    """(unit, bagian, benar) semua jawaban per (kelas, mapel), urut dari yang paling lama. Satu query untuk semua pelajaran."""
    marks: dict[tuple[int, str], list[tuple[int, int, bool]]] = {}
    for grade, subject, unit, skill, right in db.execute(
        select(
            SchoolAttempt.grade,
            SchoolAttempt.subject,
            SchoolAnswer.unit,
            SchoolAnswer.skill,
            SchoolAnswer.answer == SchoolAnswer.right_answer,
        )
        .join(SchoolAttempt, SchoolAnswer.attempt_id == SchoolAttempt.id)
        .where(SchoolAttempt.child_id == child.id)
        .order_by(SchoolAnswer.id)
    ):
        marks.setdefault((grade, subject), []).append((unit, skill, right))
    return marks


def _progress(db: Session, child: Child, grade: int, subject: str) -> dict:
    units = GRADES.get(grade, {}).get(subject)
    if not units:
        raise HTTPException(404, "Pelajaran tidak ditemukan.")
    attempts: dict[tuple[str, int], list] = {}
    for a in db.execute(
        select(SchoolAttempt.kind, SchoolAttempt.number, SchoolAttempt.score, SchoolAttempt.passed)
        .where(SchoolAttempt.child_id == child.id, SchoolAttempt.grade == grade, SchoolAttempt.subject == subject)
        .order_by(SchoolAttempt.id)
    ):
        attempts.setdefault(("unit" if a.kind != "semester" else a.kind, a.number), []).append(a)
    answers = _answers(db, child, grade, subject)
    recent = skill_report((a.unit, a.skill, a.answer == a.right_answer) for a in answers)

    result = []
    unlocked = True
    for number, unit in enumerate(units, 1):
        history = attempts.get(("unit", number), [])
        tests = [a for a in history if a.kind == "tes"]
        best = max((a.score for a in tests), default=None)
        passed = any(a.passed for a in tests)
        # Setelah tes gagal, bagian yang lemah dilatih dulu sebelum tes lagi.
        last_test = max((i for i, a in enumerate(history) if a.kind == "tes"), default=-1)
        practiced = any(a.kind == "latihan" and a.passed for a in history[last_test + 1 :])
        result.append(
            {
                "number": number,
                "title": unit.title,
                "goal": unit.goal,
                "intro": unit.intro,
                "tip": unit.tip,
                "status": "lulus" if passed else "terbuka" if unlocked else "terkunci",
                "score": best,
                "band": band(best),
                "practice_count": len(history) - len(tests),
                "test_count": len(tests),
                "can_test": passed or (unlocked and practiced),
                "skills": [
                    {
                        "title": skill.title,
                        "right": sum(recent.get((number, i), ())),
                        "total": len(recent.get((number, i), ())),
                        "weak": is_weak(recent.get((number, i), ())),
                    }
                    for i, skill in enumerate(unit.skills)
                ],
            }
        )
        unlocked = passed

    semesters = []
    for semester in (1, 2):
        included = [result[n - 1] for n in semester_units(units, semester)]
        tests = attempts.get(("semester", semester), [])
        best = max((a.score for a in tests), default=None)
        score = semester_score([u["score"] for u in included], best)
        semesters.append(
            {
                "number": semester,
                "first_unit": included[0]["number"],
                "last_unit": included[-1]["number"],
                "can_test": all(u["status"] == "lulus" for u in included),
                "test_count": len(tests),
                "test_score": best,
                "score": score,
                "band": band(score),
            }
        )
    wrong = [a for a in reversed(answers) if a.answer != a.right_answer]
    return {
        "grade": grade,
        "subject": subject,
        "title": SUBJECTS[subject],
        "units": result,
        "semesters": semesters,
        "mistakes": [
            {"unit": a.unit, "prompt": a.prompt, "picture": a.picture, "answer": a.answer, "right_answer": a.right_answer}
            for a in wrong[:MAX_MISTAKES]
        ],
    }


def _units_for(db: Session, child: Child, grade: int, subject: str, kind: str, number: int) -> range:
    """Unit yang boleh muncul dalam sesi ini. Menolak sesi yang belum terbuka."""
    progress = _progress(db, child, grade, subject)
    if kind == "semester":
        semester = next((s for s in progress["semesters"] if s["number"] == number), None)
        if not semester:
            raise HTTPException(404, "Semester tidak ditemukan.")
        if not semester["can_test"]:
            raise HTTPException(409, f"Tes semester {number} terbuka setelah semua unitnya lulus.")
        return semester_units(GRADES[grade][subject], number)
    unit = next((u for u in progress["units"] if u["number"] == number), None)
    if not unit:
        raise HTTPException(404, "Unit tidak ditemukan.")
    if unit["status"] == "terkunci":
        raise HTTPException(409, f"Unit {number} terbuka setelah tes unit {number - 1} bernilai {PASS_SCORE} ke atas.")
    if kind == "tes" and not unit["can_test"]:
        raise HTTPException(409, "Tes terbuka setelah latihan selesai.")
    return range(number, number + 1)


@router.get("")
def overview(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Semua kelas dan mata pelajarannya, dengan banyaknya unit yang lulus."""
    passed = passed_units(db, [child.id])
    return {
        "grades": [
            {
                "grade": grade,
                "subjects": [
                    {"id": s, "title": SUBJECTS[s], "total": len(units), "passed": passed.get((child.id, grade, s), 0)}
                    for s, units in subjects.items()
                ],
            }
            for grade, subjects in GRADES.items()
        ]
    }


@router.get("/attempts", response_model=list[SchoolAttemptOut])
def history(
    grade: int,
    subject: str,
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
    before: int | None = Query(default=None, description="Ambil riwayat dengan id lebih kecil"),
    limit: int = Query(default=30, ge=1, le=100),
):
    query = (
        select(SchoolAttempt)
        .where(SchoolAttempt.child_id == child.id, SchoolAttempt.grade == grade, SchoolAttempt.subject == subject)
        .options(selectinload(SchoolAttempt.items))
        .order_by(SchoolAttempt.id.desc())
        .limit(limit)
    )
    if before is not None:
        query = query.where(SchoolAttempt.id < before)
    return db.scalars(query).all()


@router.post("/attempts", response_model=SchoolSaved, status_code=201)
def save_attempt(
    data: SchoolAttemptIn,
    child: Child = Depends(owned_child),
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
):
    units = _units_for(db, child, data.grade, data.subject, data.kind, data.number)
    items = []
    first: dict[str, bool] = {}
    last: dict[str, bool] = {}
    weak: set[tuple[int, int]] = set()
    for i in data.items:
        # Soalnya dibuat ulang di sini, jadi kunci jawabannya tidak diambil dari browser.
        q = build_question(data.grade, data.subject, i.id)
        if not q or q["unit"] not in units or i.answer not in q["options"]:
            raise HTTPException(422, "Soal yang dijawab tidak sesuai dengan pelajaran ini.")
        right = i.answer == q["answer"]
        first.setdefault(i.id, right)
        last[i.id] = right
        if not right:
            weak.add((q["unit"], q["skill"]))
        items.append(
            SchoolAnswer(
                unit=q["unit"],
                skill=q["skill"],
                prompt=q["prompt"],
                picture=q["picture"],
                answer=i.answer,
                right_answer=q["answer"],
                duration_ms=i.duration_ms,
            )
        )
    count = QUESTION_COUNT[data.kind]
    if data.kind != "latihan" and not len(first) == len(items) == count:
        raise HTTPException(422, "Semua soal tes harus dijawab satu kali.")

    score = 100 * sum(first.values()) // len(first)
    passed = len(last) >= count and all(last.values()) if data.kind == "latihan" else score >= PASS_SCORE
    attempt = SchoolAttempt(
        child_id=child.id,
        login_session_id=session.id,
        grade=data.grade,
        subject=data.subject,
        kind=data.kind,
        number=data.number,
        score=score,
        passed=passed,
        items=items,
    )
    db.add(attempt)
    db.commit()

    progress = _progress(db, child, data.grade, data.subject)
    content = GRADES[data.grade][data.subject]
    following = progress["units"][data.number] if data.kind != "semester" and data.number < len(content) else None
    return {
        "attempt": attempt,
        "band": band(score),
        "weak": [content[u - 1].skills[s].title for u, s in sorted(weak)],
        "can_test": data.kind != "semester" and progress["units"][data.number - 1]["can_test"],
        "next_unit": following["number"] if following and following["status"] != "terkunci" else None,
        "open_semester": next(
            (s["number"] for s in progress["semesters"]
             if data.kind == "tes" and s["can_test"] and not s["test_count"] and s["last_unit"] == data.number),
            None,
        ),
    }


@router.get("/{grade}/{subject}")
def progress(grade: int, subject: str, child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Unit, nilai, bagian yang lemah, dan kesalahan terbaru satu mata pelajaran."""
    return _progress(db, child, grade, subject)


@router.get("/{grade}/{subject}/{kind}/{number}/questions")
def questions(
    grade: int,
    subject: str,
    kind: Literal["latihan", "tes", "semester"],
    number: int,
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
):
    units = _units_for(db, child, grade, subject, kind, number)
    wrong = None
    if kind == "latihan":
        recent = skill_report((a.unit, a.skill, a.answer == a.right_answer) for a in _answers(db, child, grade, subject))
        wrong = {slot: len(r) - sum(r) for slot, r in recent.items()}
    unit = GRADES[grade][subject][number - 1] if kind != "semester" else None
    return {
        "title": unit.title if unit else f"{SUBJECTS[subject]} semester {number}",
        "intro": unit.intro if unit and kind == "latihan" else None,
        "items": pick(grade, subject, units, QUESTION_COUNT[kind], wrong),
    }
