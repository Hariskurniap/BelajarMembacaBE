"""Pelajaran SD kelas 1-3: pemilihan soal dan penilaian. Tidak menyentuh database.

Isi materinya di school_math.py dan school_language.py.
"""

import random
import re
from collections import defaultdict, deque
from collections.abc import Iterable

from . import school_language, school_math
from .school_types import Unit

SUBJECTS = {"matematika": "Matematika", "bahasa": "Bahasa Indonesia"}
GRADES: dict[int, dict[str, list[Unit]]] = {
    1: {"matematika": school_math.GRADE_1, "bahasa": school_language.GRADE_1},
    2: {"matematika": school_math.GRADE_2, "bahasa": school_language.GRADE_2},
    3: {"matematika": school_math.GRADE_3, "bahasa": school_language.GRADE_3},
}
UNIT_COUNT = sum(len(units) for subjects in GRADES.values() for units in subjects.values())

QUESTION_COUNT = {"latihan": 5, "tes": 10, "semester": 20}
PASS_SCORE = 70  # nilai minimal supaya unit berikutnya terbuka
BANDS = [(85, "mahir"), (70, "cakap"), (50, "berkembang"), (0, "bimbingan")]
UNIT_WEIGHT, SEMESTER_WEIGHT = 70, 30  # persen nilai semester
RECENT_ANSWERS = 10  # jawaban terakhir tiap bagian yang dievaluasi
MIN_ANSWERS = 3  # sebelum ini, bagian belum bisa disebut lemah
MAX_MISTAKES = 6


def band(score: int | None) -> str | None:
    return None if score is None else next(name for low, name in BANDS if score >= low)


def semester_units(units: list[Unit], semester: int) -> range:
    """Nomor unit satu semester; semester 1 mendapat separuh pertama."""
    half = (len(units) + 1) // 2
    return range(1, half + 1) if semester == 1 else range(half + 1, len(units) + 1)


def build_question(grade: int, subject: str, question_id: str) -> dict | None:
    """Soal dari id-nya, "unit.bagian.benih". Hasilnya selalu sama; None bila id-nya tidak dikenal."""
    if not re.fullmatch(r"[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,6}", question_id):
        return None
    unit, skill, _ = map(int, question_id.split("."))
    units = GRADES[grade][subject]
    if not (1 <= unit <= len(units) and skill < len(units[unit - 1].skills)):
        return None
    r = random.Random(f"{grade}/{subject}/{question_id}")
    q = units[unit - 1].skills[skill].make(r)
    options = [q.answer, *q.wrong]
    r.shuffle(options)
    return {
        "id": question_id,
        "unit": unit,
        "skill": skill,
        "prompt": q.prompt,
        "picture": q.picture,
        "passage": q.passage,
        "options": options,
        "answer": q.answer,
    }


def pick(grade: int, subject: str, units: Iterable[int], count: int, wrong: dict[tuple[int, int], int] | None = None) -> list[dict]:
    """Soal yang berbeda-beda. `wrong` (latihan) berisi banyaknya kesalahan tiap bagian: makin banyak, makin sering muncul."""
    slots = [(u, s) for u in units for s in range(len(GRADES[grade][subject][u - 1].skills))]
    random.shuffle(slots)
    picked: dict[tuple[str, str | None], dict] = {}
    turn = 0
    while len(picked) < count:
        if wrong is not None and turn >= len(slots):  # tiap bagian muncul dulu satu kali
            unit, skill = random.choices(slots, [1 + 2 * wrong.get(s, 0) for s in slots])[0]
        else:
            unit, skill = slots[turn % len(slots)]
        turn += 1
        for _ in range(30):
            q = build_question(grade, subject, f"{unit}.{skill}.{random.randrange(1_000_000)}")
            if (q["prompt"], q["picture"]) not in picked:
                picked[q["prompt"], q["picture"]] = q
                break
        if turn > 50 * count:
            raise RuntimeError(f"Soal kelas {grade} {subject} tidak cukup.")
    questions = list(picked.values())
    random.shuffle(questions)
    # Soal dengan bacaan yang sama dikumpulkan, supaya anak cukup membaca satu kali.
    order = {}
    for i, q in enumerate(questions):
        order.setdefault(q["passage"] or i, len(order))
    return sorted(questions, key=lambda q: order[q["passage"]] if q["passage"] else order[questions.index(q)])


def skill_report(answers: Iterable[tuple[int, int, bool]]) -> dict[tuple[int, int], deque[bool]]:
    """Jawaban terakhir tiap (unit, bagian). `answers` urut dari yang paling lama."""
    recent: dict[tuple[int, int], deque[bool]] = defaultdict(lambda: deque(maxlen=RECENT_ANSWERS))
    for unit, skill, right in answers:
        recent[unit, skill].append(right)
    return recent


def is_weak(recent: deque[bool]) -> bool:
    return len(recent) >= MIN_ANSWERS and 100 * sum(recent) < PASS_SCORE * len(recent)


def semester_score(unit_scores: list[int | None], test: int | None) -> int | None:
    """70% rata-rata tes unit + 30% tes semester. None bila belum lengkap."""
    if test is None or None in unit_scores:
        return None
    return round((UNIT_WEIGHT * sum(unit_scores) / len(unit_scores) + SEMESTER_WEIGHT * test) / 100)
