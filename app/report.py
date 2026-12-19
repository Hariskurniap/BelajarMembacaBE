"""Rapor kemampuan membaca: kelebihan dan yang perlu difokuskan, dari tanda tepat (✓) per bagian.

Hanya bacaan yang punya tanda tepat yang dipakai, sebab hanya di situ setiap suku kata atau kata
dinilai satu per satu: tepat, diulang, dan berapa lama anak berhenti sebelum membacanya dengan tepat.
Seperti evaluasi lainnya, tiap bagian dinilai dari beberapa bacaan terakhirnya saja, supaya yang
sudah dikuasai pindah sendiri dari "perlu difokuskan" ke "kelebihan".
"""

from collections import defaultdict, deque
from collections.abc import Iterable
from datetime import datetime, timedelta
from typing import NamedTuple

from .evaluation import RECENT_READINGS, SYLLABLE_STAGES, split_parts

MIN_READINGS = 3  # baru disebut dikuasai setelah dibaca tepat sekurang-kurangnya sekian kali
MAX_ROWS = 8
TREND_DAYS = 14


class Reading(NamedTuple):
    stage: int
    kind: str  # jenis materi tahapnya, penentu batas waktu
    created_at: datetime
    text: str
    repeats: list[int] | None
    checks: list[int | None]


class Part(NamedTuple):
    right: bool
    repeats: int
    pause_ms: int | None  # waktu sejak bagian tepat sebelumnya (atau sejak muncul) sampai bagian ini tepat
    budget_ms: float  # jeda yang wajar: batas waktu materinya dibagi banyak bagiannya


def part_kind(stage: int, part: str) -> str:
    """Sama dengan pembagian di evaluation._units."""
    return "huruf" if len(part) == 1 else "suku_kata" if stage <= SYLLABLE_STAGES else "kata"


def _parts(reading: Reading, limits: dict[str, int]) -> Iterable[tuple[tuple[str, str], Part]]:
    parts = split_parts(reading.text)
    budget = 1000 * limits[reading.kind] / len(parts)
    repeats = reading.repeats or [0] * len(parts)
    previous = 0
    for part, count, check in zip(parts, repeats, reading.checks):
        pause = None
        if check is not None:
            pause = max(0, check - previous)
            previous = check
        clean = part.strip(".,?!").lower()
        yield (part_kind(reading.stage, clean), clean), Part(check is not None, count, pause, budget)


def _share(counts: list[int]) -> int | None:
    right, total = counts
    return round(100 * right / total) if total else None


def build_report(readings: Iterable[Reading], limits: dict[str, int], now: datetime) -> dict:
    """`readings` urut dari yang paling lama. `limits` batas waktu (detik) per jenis materi."""
    recent: dict[tuple[str, str], deque[Part]] = defaultdict(lambda: deque(maxlen=RECENT_READINGS))
    trend = {"now": [0, 0], "before": [0, 0]}  # [bagian tepat, semua bagian]
    pauses = {"now": [], "before": []}
    count = 0
    for reading in readings:
        count += 1
        age = now - reading.created_at
        period = "now" if age <= timedelta(days=TREND_DAYS) else "before" if age <= timedelta(days=2 * TREND_DAYS) else None
        for unit, part in _parts(reading, limits):
            recent[unit].append(part)
            if period:
                trend[period][0] += part.right
                trend[period][1] += 1
                if part.pause_ms is not None:
                    pauses[period].append(part.pause_ms)

    strengths, focus = [], []
    for (kind, text), history in recent.items():
        timed = [p.pause_ms for p in history if p.pause_ms is not None]
        row = {
            "text": text,
            "kind": kind,
            "readings": len(history),
            "right": sum(p.right for p in history),
            "repeats": sum(p.repeats for p in history),
            "average_pause_ms": round(sum(timed) / len(timed)) if timed else None,
            "budget_ms": round(sum(p.budget_ms for p in history) / len(history)),
        }
        reasons = []
        if row["repeats"]:
            reasons.append("diulang")
        if row["right"] < row["readings"] and not row["repeats"]:
            reasons.append("belum_tepat")
        if row["average_pause_ms"] is not None and row["average_pause_ms"] > row["budget_ms"]:
            reasons.append("lama")
        if reasons:
            focus.append({**row, "reasons": reasons})
        elif row["readings"] >= MIN_READINGS:
            strengths.append(row)

    # Yang paling sering gagal didahulukan; kelebihan diurutkan dari yang paling cepat dan paling sering.
    focus.sort(key=lambda r: (r["right"] / r["readings"], -r["repeats"], -(r["average_pause_ms"] or 0), r["text"]))
    strengths.sort(key=lambda r: (r["average_pause_ms"] or 0, -r["readings"], r["text"]))
    average = lambda xs: round(sum(xs) / len(xs)) if xs else None  # noqa: E731
    return {
        "readings": count,
        "strengths": strengths[:MAX_ROWS],
        "strength_count": len(strengths),
        "focus": focus[:MAX_ROWS],
        "focus_count": len(focus),
        "trend_days": TREND_DAYS,
        "accuracy": {"now": _share(trend["now"]), "before": _share(trend["before"])},
        "pause_ms": {"now": average(pauses["now"]), "before": average(pauses["before"])},
    }
