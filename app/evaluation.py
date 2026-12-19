"""Menghitung huruf, suku kata, kata, dan kalimat yang paling sering diulang anak.

Yang dihitung hanya beberapa bacaan terakhir, supaya bagian yang sudah dikuasai
hilang sendiri dari evaluasi dan dari prioritas soal ujian.
"""

import re
from collections import defaultdict, deque
from collections.abc import Iterable

RECENT_READINGS = 5
MAX_ROWS = 10
MAX_SOURCES = 3
MAX_TIME_ROWS = 10
NOT_FLUENT = {"belum": 2, "ragu": 1, "lancar": 0}  # tambahan prioritas ujian
# Sampai tahap ini materi dipenggal per suku kata (ku-da); sesudahnya per kata atau kalimat.
SYLLABLE_STAGES = 6

Unit = tuple[str, str]  # (jenis, teks)


def split_parts(text: str) -> list[str]:
    """Bagian yang dihitung sendiri-sendiri: ku-da menjadi ku, da; kalimat menjadi kata.

    Harus sama dengan splitParts di FE/src/ui.jsx.
    """
    return re.split(r"[ -]", text)


def _units(stage: int, text: str, repeats: list[int]) -> dict[Unit, int]:
    """Pengulangan tiap bagian, ditambah jumlah untuk kata atau kalimat utuhnya."""
    counts: dict[Unit, int] = defaultdict(int)
    parts = split_parts(text)
    for part, count in zip(parts, repeats):
        part = part.strip(".,?!").lower()
        kind = "huruf" if len(part) == 1 else "suku_kata" if stage <= SYLLABLE_STAGES else "kata"
        counts[kind, part] += count
    if len(parts) > 1:
        # bu-ku dan buku adalah kata yang sama.
        whole = ("kalimat", text) if " " in text else ("kata", text.replace("-", ""))
        counts[whole] = sum(repeats)
    return counts


def reading_times(
    readings: Iterable[tuple[str, str, int]], max_rows: int | None = MAX_TIME_ROWS
) -> dict[str, list[dict]]:
    """Materi yang paling lama dibaca, menurut rata-rata beberapa bacaan terakhir.

    `readings` berisi (jenis, materi, milidetik), urut dari yang paling lama dicatat.
    """
    recent: dict[Unit, deque[int]] = defaultdict(lambda: deque(maxlen=RECENT_READINGS))
    for kind, text, duration in readings:
        # bu-ku dan buku adalah kata yang sama.
        recent[kind, text.replace("-", "")].append(duration)
    rows: dict[str, list[dict]] = {"huruf": [], "suku_kata": [], "kata": [], "kalimat": []}
    for (kind, text), times in recent.items():
        rows[kind].append(
            {
                "text": text,
                "average_ms": round(sum(times) / len(times)),
                "last_ms": times[-1],
                "longest_ms": max(times),
            }
        )
    for kind, found in rows.items():
        found.sort(key=lambda r: (-r["average_ms"], r["text"]))
        rows[kind] = found[:max_rows]
    return rows


def overlap(repeated: dict[str, list[dict]], timed: dict[str, list[dict]], limits: dict[str, int]) -> dict:
    """Irisan: materi yang diulang dan sekaligus rata-rata waktunya melewati batas (detik)."""
    rows = {}
    for kind, found in repeated.items():
        slow = {r["text"]: r["average_ms"] for r in timed[kind] if r["average_ms"] > 1000 * limits[kind]}
        both = [
            {"text": r["text"], "repeats": r["repeats"], "average_ms": slow[r["text"]]}
            for r in found
            if r["text"] in slow
        ]
        both.sort(key=lambda r: (-r["repeats"], -r["average_ms"], r["text"]))
        rows[kind] = both[:MAX_ROWS]
    return rows


class Evaluation:
    def __init__(self, readings: Iterable[tuple[int, str, list[int] | None]]):
        """`readings` berisi (tahap, materi, pengulangan), urut dari yang paling lama."""
        self.recent: dict[Unit, deque[tuple[int, str]]] = defaultdict(
            lambda: deque(maxlen=RECENT_READINGS)
        )
        for stage, text, repeats in readings:
            if repeats is None:  # dicatat sebelum ada hitungan pengulangan
                continue
            for unit, count in _units(stage, text, repeats).items():
                self.recent[unit].append((count, text))

    def _total(self, unit: Unit) -> int:
        return sum(count for count, _ in self.recent.get(unit, ()))

    def exam_priority(self, stage: int, text: str, results: Iterable[str]) -> int:
        """Makin besar, makin perlu ditanyakan. 0 berarti tidak ada kendala."""
        units = _units(stage, text, [0] * len(split_parts(text)))
        return sum(map(self._total, units)) + sum(NOT_FLUENT[r] for r in results)

    def report(self, max_rows: int | None = MAX_ROWS) -> dict[str, list[dict]]:
        rows: dict[str, list[dict]] = {"huruf": [], "suku_kata": [], "kata": [], "kalimat": []}
        for (kind, text), readings in self.recent.items():
            total = self._total((kind, text))
            if not total or kind == "huruf":
                continue
            sources = dict.fromkeys(
                source for count, source in reversed(readings)
                if count and source.replace("-", "") != text
            )
            rows[kind].append(
                {
                    "text": text,
                    "repeats": total,
                    "readings": len(readings),
                    "last": readings[-1][0],
                    "sources": list(sources)[:MAX_SOURCES],
                }
            )
        for found in rows.values():
            found.sort(key=lambda r: (-r["repeats"], -r["last"], r["text"]))
        rows["huruf"] = self._letters()
        return {kind: found[:max_rows] for kind, found in rows.items()}

    def _letters(self) -> list[dict]:
        """Huruf dinilai dari huruf tunggal dan dari suku kata yang memuatnya.

        Diurutkan menurut rata-rata, sebab huruf seperti "a" muncul jauh lebih sering.
        """
        totals: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        sources: dict[str, dict[str, int]] = defaultdict(dict)
        for (kind, text), readings in self.recent.items():
            if kind not in ("huruf", "suku_kata"):
                continue
            total = self._total((kind, text))
            for letter in set(text):
                totals[letter][0] += total
                totals[letter][1] += len(readings)
                if total and text != letter:
                    sources[letter][text] = total
        rows = [
            {
                "text": letter,
                "repeats": repeats,
                "readings": readings,
                "last": None,
                "sources": sorted(sources[letter], key=lambda s: (-sources[letter][s], s))[:MAX_SOURCES],
            }
            for letter, (repeats, readings) in totals.items()
            if repeats
        ]
        return sorted(rows, key=lambda r: (-r["repeats"] / r["readings"], -r["repeats"], r["text"]))
