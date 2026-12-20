"""Kalender belajar: tiap hari, apakah anak belajar, bermain, atau keduanya, dan berapa lama.

Belajar = latihan dan ujian membaca, aritmatika, dan pelajaran kelas 1–3. Lamanya adalah jumlah waktu
menjawab tiap soal (dari soal tampil sampai dijawab atau dinilai), jadi jeda di antara soal tidak ikut.
Bermain = level permainan yang selesai (lamanya dari level tampil sampai selesai), dan permainan bersama
(Balap Logika, Ular Tangga, Catur) yang selesai, dari mulai sampai selesai.
Hari dihitung menurut waktu Indonesia bagian barat (WIB), sama dengan laporan potensi.
"""

import re
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import get_db
from .deps import owned_child
from .models import ArithmeticAnswer, ArithmeticAttempt, Attempt, AttemptItem, Child, FamilyGame, GameResult, SchoolAnswer, SchoolAttempt

router = APIRouter(prefix="/api/children/{child_id}/calendar")
WIB = timezone(timedelta(hours=7))


def _learning(db: Session, child: Child, start: datetime, end: datetime):
    """(waktu, milidetik) tiap latihan atau ujian dalam rentang ini."""
    for attempt, item in (
        (Attempt, AttemptItem),
        (ArithmeticAttempt, ArithmeticAnswer),
        (SchoolAttempt, SchoolAnswer),
    ):
        yield from db.execute(
            select(attempt.created_at, func.coalesce(func.sum(item.duration_ms), 0))
            .outerjoin(item, item.attempt_id == attempt.id)
            .where(attempt.child_id == child.id, attempt.created_at >= start, attempt.created_at < end)
            .group_by(attempt.id)
        ).all()


def _first_month(db: Session, child: Child) -> str | None:
    """Bulan kegiatan pertama anak, supaya kalender tidak bisa mundur ke bulan yang pasti kosong."""
    firsts = [
        db.scalar(select(func.min(model.created_at)).where(model.child_id == child.id))
        for model in (Attempt, ArithmeticAttempt, SchoolAttempt, GameResult, FamilyGame)
    ]
    firsts = [f for f in firsts if f is not None]
    return min(firsts).astimezone(WIB).strftime("%Y-%m") if firsts else None


def build_calendar(month: str, learning, playing, today: date, first_month: str | None) -> dict:
    """`learning` dan `playing`: (waktu, milidetik) tiap kegiatan. Semua hari di bulan ini ikut, yang kosong bernilai 0."""
    year, number = map(int, month.split("-"))
    days = {
        date(year, number, d).isoformat(): {"learn_ms": 0, "play_ms": 0, "learn_count": 0, "play_count": 0}
        for d in range(1, monthrange(year, number)[1] + 1)
    }
    for kind, rows in (("learn", learning), ("play", playing)):
        for at, ms in rows:
            day = days.get(at.astimezone(WIB).date().isoformat())
            if day is not None:
                day[f"{kind}_ms"] += max(0, ms or 0)
                day[f"{kind}_count"] += 1
    return {
        "month": month,
        "today": today.isoformat(),
        "first_month": first_month,
        "days": [{"date": d, **v} for d, v in days.items()],
    }


@router.get("")
def calendar(month: str | None = None, child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Kegiatan per hari dalam satu bulan (YYYY-MM, bawaannya bulan ini menurut WIB)."""
    today = datetime.now(WIB).date()
    month = month or today.strftime("%Y-%m")
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise HTTPException(422, "Bulan harus ditulis TTTT-BB, misalnya 2026-12.")
    year, number = map(int, month.split("-"))
    start = datetime(year, number, 1, tzinfo=WIB)
    end = datetime(year + number // 12, number % 12 + 1, 1, tzinfo=WIB)
    learning = list(_learning(db, child, start, end))
    playing = [
        row
        for model in (GameResult, FamilyGame)
        for row in db.execute(
            select(model.created_at, model.duration_ms)
            .where(model.child_id == child.id, model.created_at >= start, model.created_at < end)
        ).all()
    ]
    return build_calendar(month, learning, playing, today, _first_month(db, child))
