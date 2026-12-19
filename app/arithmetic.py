"""Materi aritmatika, pemilihan soal, dan evaluasi kesalahannya. Tidak menyentuh database.

Topik "angka" (mengenal angka) memakai soal (n, 0): jawabannya n sendiri.
Menambah tahap cukup di TOPICS. `high` adalah angka terbesar di dalam soal:
hasil penjumlahan, atau bilangan yang dikurangi. Pengecoh tidak boleh melebihinya.
"""

import random
from collections import defaultdict, deque
from functools import cache
from collections.abc import Iterable

SESSION_SIZE = 10  # soal dalam satu latihan atau ujian; tiap tahap harus punya minimal sebanyak ini
MAX_HARD_QUESTIONS = 5  # soal ujian yang boleh diambil dari yang belakangan ini salah atau lama
RECENT_ANSWERS = 5  # yang dievaluasi; soal yang sudah dikuasai hilang sendiri
MAX_ROWS = 10
# Batas waktu menjawab (detik) tiap tahap bila orang tua belum mengaturnya di Data anak.
# Berlaku per nomor tahap untuk semua topik; tiap nomor tahap di TOPICS harus ada di sini.
DEFAULT_TIME_LIMITS = {"1": 10, "2": 15, "3": 15, "4": 20, "5": 15, "6": 20, "7": 30, "8": 30}

Fact = tuple[int, int]  # (a, b)

# Bentuk soal. Angkanya sama, cara bertanyanya berbeda; yang dikuasai tetap dihitung per (a, b).
# hasil: 3 + 2 = ?   terbalik: ? = 3 + 2   kanan: 3 + ? = 5   kiri: ? + 2 = 5
# gambar: 🍎🍎🍎 + 🍎🍎 tanpa angka   cerita: soal cerita bergambar
# bersusun: atas-bawah, satuan di bawah satuan dan puluhan di bawah puluhan
FORMS = ("hasil", "terbalik", "kanan", "kiri", "gambar", "cerita", "bersusun")
# Mengenal angka. nama: "tujuh" -> 7   hitung: 🍎 x 7 -> 7   urutan: 6, ?, 8 -> 7
NUMBER_FORMS = ("nama", "hitung", "urutan")
MISSING_FORMS = ("kanan", "kiri")  # yang dicari salah satu bilangannya, bukan hasilnya


def _stage(
    number: int,
    title: str,
    facts: list[Fact],
    options: int,
    subtract: bool = False,
    forms: tuple[str, ...] = ("hasil",),
    sections: list[dict] | None = None,
) -> dict:
    high = max(a if subtract else a + b for a, b in facts)
    return {
        "number": number, "title": title, "facts": facts, "options": options, "high": high, "forms": forms,
        "sections": sections,
    }


def _section(number: int, title: str, forms: tuple[str, ...], extra_seconds: int = 0) -> dict:
    """Bagian dari satu tahap: soalnya sama, bentuknya berbeda. Bagian terbuka berurutan, masing-masing
    dengan latihan dan ujiannya sendiri, dan tahapnya lulus setelah ujian bagian terakhir lulus.
    `extra_seconds` ditambahkan ke batas waktu tahap, misalnya karena ceritanya perlu dibaca dulu."""
    return {"number": number, "title": title, "forms": forms, "extra_seconds": extra_seconds}


def _sums(low: int, high: int) -> list[Fact]:
    """Penjumlahan dua bilangan 1 ke atas dengan hasil dari `low` sampai `high`."""
    return [(a, total - a) for total in range(low, high + 1) for a in range(1, total)]


def _differences(low: int, high: int) -> list[Fact]:
    """Pengurangan dari `low` sampai `high`, hasilnya minimal 1."""
    return [(total, b) for total in range(low, high + 1) for b in range(1, total)]


def _spread(facts: list[Fact], count: int) -> list[Fact]:
    """Sebanyak `count` soal yang tersebar merata, supaya tahapnya tetap bisa dikuasai."""
    step = len(facts) / count
    return [facts[int(i * step)] for i in range(count)] if len(facts) > count else facts


def _ones(n: int) -> int:
    return n % 10



def _addition_sections(tens: bool = False) -> list[dict]:
    """Bagian yang sama untuk setiap tahap penjumlahan, dari yang paling sederhana.
    `tens`: angkanya puluhan, jadi gambarnya batang sepuluhan dan lebih lama dihitung."""
    return [
        _section(1, "Penjumlahan angka", ("hasil",)),
        _section(2, "Dengan gambar", ("gambar",), extra_seconds=5 if tens else 0),
        _section(3, "Soal cerita", ("cerita",), extra_seconds=10),
        _section(4, "Angka yang hilang", MISSING_FORMS, extra_seconds=5),
        _section(5, "Bersusun", ("bersusun",)),
    ]


def _number_sections(tens: bool = False) -> list[dict]:
    """Bagian untuk tiap tahap mengenal angka. Soalnya selalu diacak, tidak urut 1, 2, 3,
    supaya anak benar-benar mengenali angkanya, bukan menghafal urutannya."""
    return [
        _section(1, "Nama angka", ("nama",)),
        _section(2, "Hitung benda", ("hitung",), extra_seconds=5 if tens else 0),
        _section(3, "Sebelum dan sesudah", ("urutan",)),
    ]


def _numbers(values: Iterable[int]) -> list[Fact]:
    return [(n, 0) for n in values]


TENS = range(10, 100, 10)
TWO_DIGITS = [n for n in range(11, 100) if n % 10]  # bilangan dua angka yang satuannya bukan 0

TOPICS = {
    "angka": {
        "title": "Mengenal angka",
        "stages": [
            _stage(1, "Angka 1 sampai 10", _numbers(range(1, 11)), options=3, sections=_number_sections()),
            _stage(2, "Angka 11 sampai 20", _numbers(range(11, 21)), options=3, sections=_number_sections(tens=True)),
            _stage(
                3,
                "Angka 21 sampai 100",
                _spread(_numbers(range(21, 101)), 30),
                options=3,
                sections=_number_sections(tens=True),
            ),
        ],
    },
    "penjumlahan": {
        "title": "Penjumlahan",
        "stages": [
            _stage(1, "Hasil sampai 5", _sums(2, 5), options=2, sections=_addition_sections()),
            _stage(2, "Hasil 6 sampai 10", _sums(6, 10), options=2, sections=_addition_sections()),
            # 10 + 4, 7 + 10: mengenal belasan sebagai sepuluh dan sekian.
            _stage(
                3,
                "Sepuluh ditambah satuan",
                [(10, n) for n in range(1, 11)] + [(n, 10) for n in range(1, 10)],
                options=3,
                sections=_addition_sections(tens=True),
            ),
            # 8 + 5: hasilnya melewati sepuluh.
            _stage(
                4,
                "Melewati sepuluh",
                [(a, b) for a in range(2, 10) for b in range(2, 10) if a + b > 10],
                options=3,
                sections=_addition_sections(),
            ),
            # 30 + 40: seperti 3 + 4, tapi puluhan. 10 + 10 sudah ada di tahap 3.
            _stage(
                5,
                "Puluhan bulat",
                [(a, b) for a in TENS for b in TENS if a + b <= 100 and a + b > 20],
                options=3,
                sections=_addition_sections(tens=True),
            ),
            # 23 + 4 dan 5 + 31: satuannya tidak sampai sepuluh.
            _stage(
                6,
                "Dua angka ditambah satuan",
                _spread([(a, b) for a in TWO_DIGITS for b in range(1, 10) if _ones(a) + b < 10], 60)
                + _spread([(b, a) for a in TWO_DIGITS for b in range(1, 10) if _ones(a) + b < 10], 30),
                options=3,
                sections=_addition_sections(tens=True),
            ),
            # 23 + 45: puluhan ditambah puluhan, satuan ditambah satuan.
            _stage(
                7,
                "Dua angka ditambah dua angka",
                _spread([(a, b) for a in TWO_DIGITS for b in TWO_DIGITS if _ones(a) + _ones(b) < 10 and a + b < 100], 90),
                options=3,
                sections=_addition_sections(tens=True),
            ),
            # 27 + 5: satuannya lewat sepuluh, jadi puluhannya bertambah satu (menyimpan).
            _stage(
                8,
                "Menyimpan",
                _spread([(a, b) for a in TWO_DIGITS if a > 20 for b in range(2, 10) if _ones(a) + b >= 10 and a + b < 100], 90),
                options=3,
                sections=_addition_sections(tens=True),
            ),
        ],
    },
    "pengurangan": {
        "title": "Pengurangan",
        "stages": [
            _stage(1, "Mengurangi dari 2 sampai 5", _differences(2, 5), options=2, subtract=True),
            _stage(2, "Mengurangi dari 6 sampai 10", _differences(6, 10), options=2, subtract=True),
        ],
    },
}
STAGE_COUNT = sum(len(t["stages"]) for t in TOPICS.values())
STAGE_BY_NUMBER = {topic: {s["number"]: s for s in t["stages"]} for topic, t in TOPICS.items()}


def units(stage: dict) -> list[dict]:
    """Yang dikerjakan satu per satu dalam tahap ini: bagian-bagiannya, atau tahapnya sendiri sebagai
    bagian 0 bila tidak dibagi. Tiap unit punya soal, bentuk, dan batas waktu tambahannya sendiri."""
    if not stage["sections"]:
        return [{**stage, "section": 0, "extra_seconds": 0}]
    return [
        {**stage, "section": s["number"], "title": s["title"], "forms": s["forms"], "extra_seconds": s["extra_seconds"]}
        for s in stage["sections"]
    ]


def find_unit(topic: str, number: int, section: int) -> dict | None:
    stage = STAGE_BY_NUMBER.get(topic, {}).get(number)
    return next((u for u in units(stage) if u["section"] == section), None) if stage else None


def completes_stage(topic: str, number: int, section: int) -> bool:
    """Apakah lulus ujian bagian ini berarti tahapnya lulus. Bagian 0 pada tahap yang kini dibagi adalah
    ujian dari sebelum tahap itu dibagi, dan tetap dihitung lulus."""
    stage = STAGE_BY_NUMBER.get(topic, {}).get(number)
    return bool(stage) and section in (0, units(stage)[-1]["section"])


def time_limits(custom: dict[str, int] | None) -> dict[str, int]:
    return {**DEFAULT_TIME_LIMITS, **(custom or {})}


def solve(topic: str, a: int, b: int) -> int:
    if topic == "angka":
        return a
    return a + b if topic == "penjumlahan" else a - b


def answer_of(topic: str, a: int, b: int, form: str = "hasil") -> int:
    """Jawaban yang benar untuk bentuk soal ini. Harus sama dengan answerOf di FE/src/arithmetic.jsx."""
    return b if form == "kanan" else a if form == "kiri" else solve(topic, a, b)


def as_result(topic: str, a: int, b: int, answer: int, form: str = "hasil") -> int:
    """Jawaban anak diubah menjadi hasil yang dimaksudnya, supaya semua bentuk soal bisa dibandingkan.
    Menjawab 1 untuk 3 + ? = 5 sama dengan menganggap 3 + 2 = 4."""
    if form == "kanan":
        return a + answer
    if form == "kiri":
        return answer + b
    return answer


def stage_facts(topic: str, stage: dict) -> list[Fact]:
    """Semua soal satu tahap. Angka 0 tidak dipakai, termasuk sebagai hasil."""
    return list(stage["facts"])


def make_options(topic: str, stage: dict, fact: Fact, form: str = "hasil") -> list[int]:
    """Jawaban benar dan pengecoh: meleset satu atau dua, tandanya tertukar, atau puluhannya
    meleset (lupa menyimpan) bila hasilnya sudah puluhan. Bila yang dicari angka yang hilang,
    pengecohnya juga hasilnya sendiri, karena anak sering menyalin angka di kanan tanda =."""
    a, b = fact
    right = answer_of(topic, a, b, form)
    if topic == "angka":
        # Angka tetangga, dan angka yang digitnya terbalik (12 dan 21) yang sering tertukar.
        near = {right - 2, right - 1, right + 1, right + 2, int(str(right)[::-1])}
        if right >= 20:
            near |= {right - 10, right + 10}
        wrong = [n for n in near if 1 <= n <= 100 and n != right]
        options = [right, *random.sample(wrong, stage["options"] - 1)]
        random.shuffle(options)
        return options
    if form in MISSING_FORMS:
        near = {right - 2, right - 1, right + 1, right + 2, solve(topic, a, b)}
    else:
        near = {right - 2, right - 1, right + 1, right + 2, abs(a - b) if topic == "penjumlahan" else a + b}
    if right >= 20:
        near |= {right - 10, right + 10}
    wrong = [n for n in near if 0 <= n <= stage["high"] and n != right]
    options = [right, *random.sample(wrong, stage["options"] - 1)]
    random.shuffle(options)
    return options


@cache
def _fact_stages(topic: str) -> dict[Fact, str]:
    """Nomor tahap tiap soal dalam satu topik. Tetap selama server berjalan, jadi dihitung sekali."""
    return {fact: str(stage["number"]) for stage in TOPICS[topic]["stages"] for fact in stage_facts(topic, stage)}


class Answers:
    """Beberapa jawaban terakhir untuk tiap soal dalam satu topik."""

    def __init__(self, topic: str, limits: dict[str, int], answers: Iterable[tuple], extra_seconds: int = 0):
        """`limits` dalam detik. `answers` berisi (a, b, jawaban, milidetik, bentuk), urut dari yang paling lama.
        Bentuk boleh tidak ada; artinya "hasil". `extra_seconds` ditambahkan ke semua batas waktu."""
        self.topic = topic
        self.limit_ms = {fact: 1000 * (limits[n] + extra_seconds) for fact, n in _fact_stages(topic).items()}
        self.recent: dict[Fact, deque[tuple[int, int, str]]] = defaultdict(lambda: deque(maxlen=RECENT_ANSWERS))
        for a, b, answer, duration_ms, *form in answers:
            if (a, b) in self.limit_ms:  # soal yang sudah dihapus dari TOPICS diabaikan
                self.recent[a, b].append((answer, duration_ms, form[0] if form else "hasil"))

    def is_right(self, fact: Fact, answer: int, form: str = "hasil") -> bool:
        return answer == answer_of(self.topic, *fact, form)

    def wrong(self, fact: Fact) -> list[int]:
        """Jawaban yang salah, sebagai hasil yang dimaksud anak (lihat as_result)."""
        return [
            as_result(self.topic, *fact, answer, form)
            for answer, _, form in self.recent.get(fact, ())
            if not self.is_right(fact, answer, form)
        ]

    def is_clean(self, fact: Fact, answer: int, duration_ms: int, form: str = "hasil") -> bool:
        """Benar dan tidak melewati batas. Harus sama dengan isClean di FE/src/arithmetic.jsx."""
        return self.is_right(fact, answer, form) and duration_ms <= self.limit_ms[fact]

    def problems(self, fact: Fact) -> int:
        """Banyaknya jawaban belakangan ini yang salah atau terlalu lama."""
        return sum(not self.is_clean(fact, *given) for given in self.recent.get(fact, ()))

    def is_mastered(self, fact: Fact) -> bool:
        """Jawaban terakhirnya benar dan tidak terlalu lama."""
        return fact in self.recent and self.is_clean(fact, *self.recent[fact][-1])

    def unfinished(self, facts: Iterable[Fact]) -> list[dict]:
        """Soal yang jawaban terakhirnya masih salah atau terlalu lama."""
        return [
            dict(zip(("answer", "duration_ms", "form"), self.recent[a, b][-1]), a=a, b=b)
            for a, b in facts
            if (a, b) in self.recent and not self.is_mastered((a, b))
        ]

    def pick(self, stage: dict, kind: str) -> list[dict]:
        """Soal untuk satu sesi, mengutamakan yang belakangan ini salah atau terlalu lama."""
        facts = stage_facts(self.topic, stage)
        random.shuffle(facts)
        hard = [f for f in facts if self.problems(f)]
        hard.sort(key=lambda f: (self.is_mastered(f), -self.problems(f)))
        rest = [f for f in facts if f not in hard]
        if kind == "ujian":
            hard = hard[:MAX_HARD_QUESTIONS]
            rest = [f for f in facts if f not in hard]
        else:
            rest.sort(key=lambda f: f in self.recent)  # yang belum pernah dicoba lebih dulu
        picked = (hard + rest)[:SESSION_SIZE]
        random.shuffle(picked)
        forms = []  # tiap bentuk muncul hampir sama sering; bila soalnya cukup, semuanya muncul
        while len(forms) < len(picked):
            forms += random.sample(stage["forms"], len(stage["forms"]))
        return [
            {"a": a, "b": b, "form": form, "options": make_options(self.topic, stage, (a, b), form)}
            for (a, b), form in zip(picked, forms)
        ]

    def mistakes(self) -> list[dict]:
        """Soal yang paling sering salah belakangan ini."""
        rows = [
            {"a": a, "b": b, "wrong": len(wrong), "tries": len(self.recent[a, b]), "answers": sorted(set(wrong))}
            for a, b in self.recent
            if (wrong := self.wrong((a, b)))
        ]
        rows.sort(key=lambda r: (-r["wrong"], r["tries"], r["a"], r["b"]))
        return rows[:MAX_ROWS]

    def slowest(self, facts: Iterable[Fact]) -> list[dict]:
        """Soal yang paling lama dijawab, menurut rata-rata jawaban terakhirnya."""
        rows = []
        for a, b in facts:
            if times := [ms for _, ms, _ in self.recent.get((a, b), ())]:
                average = round(sum(times) / len(times))
                rows.append({"a": a, "b": b, "average_ms": average, "last_ms": times[-1], "longest_ms": max(times)})
        rows.sort(key=lambda r: (-r["average_ms"], r["a"], r["b"]))
        return rows[:MAX_ROWS]

    def patterns(self) -> dict[str, int]:
        """Jumlah tiap jenis kesalahan: meleset satu, tanda tertukar, atau meleset lebih jauh."""
        counts = {"meleset_satu": 0, "tanda_tertukar": 0, "meleset_jauh": 0}
        for a, b in self.recent:
            swapped = abs(a - b) if self.topic == "penjumlahan" else a + b
            for answer in self.wrong((a, b)):
                if answer == swapped:
                    counts["tanda_tertukar"] += 1
                elif abs(answer - solve(self.topic, a, b)) == 1:
                    counts["meleset_satu"] += 1
                else:
                    counts["meleset_jauh"] += 1
        return counts
