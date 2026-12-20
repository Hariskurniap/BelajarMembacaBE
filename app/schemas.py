import re
from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field

from .arithmetic import DEFAULT_TIME_LIMITS as ARITHMETIC_TIME_LIMITS


def _email(value: str) -> str:
    value = value.strip().lower()
    if len(value) > 254 or not re.fullmatch(r"[^\s@\x00]+@[^\s@\x00.]+(\.[^\s@\x00.]+)+", value):
        raise ValueError("Alamat email tidak valid. Contoh: nama@gmail.com")
    return value


def _password(value: str) -> str:
    if not 8 <= len(value) <= 128:
        raise ValueError("Password harus 8–128 karakter.")
    return value


def _name(value: str) -> str:
    value = value.strip()
    if not 1 <= len(value) <= 50 or "\x00" in value:
        raise ValueError("Nama anak harus 1–50 karakter.")
    return value


def _birth_month(value: object) -> date | None:
    """"2021-05" menjadi 1 Mei 2021. Tanggal lahir lengkap sengaja ditolak."""
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", value):
        raise ValueError("Bulan dan tahun lahir tidak valid.")
    today = date.today()
    year, month = int(value[:4]), int(value[5:])
    if (year, month) > (today.year, today.month) or year < today.year - 18:
        raise ValueError("Bulan lahir tidak boleh di masa depan atau lebih dari 18 tahun lalu.")
    return date(year, month, 1)


def _note(value: str) -> str:
    value = value.strip()
    if len(value) > 500 or "\x00" in value:
        raise ValueError("Catatan maksimal 500 karakter.")
    return value


class RegisterIn(BaseModel):
    email: Annotated[str, AfterValidator(_email)]
    password: Annotated[str, AfterValidator(_password)]


class LoginIn(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str


class ChildProfile(BaseModel):
    birth_month: Annotated[date | None, BeforeValidator(_birth_month)] = None
    gender: Literal["laki-laki", "perempuan"] | None = None


class ChildIn(ChildProfile):
    name: Annotated[str, AfterValidator(_name)]


def _seconds(value: object) -> int:
    if type(value) is not int or not 1 <= value <= 300:
        raise ValueError("Batas waktu harus 1–300 detik.")
    return value


Seconds = Annotated[int, BeforeValidator(_seconds)]


def _arithmetic_limits(value: dict[str, int] | None) -> dict[str, int] | None:
    if value is not None and value.keys() != ARITHMETIC_TIME_LIMITS.keys():
        raise ValueError("Batas waktu harus diisi untuk semua tahap aritmatika.")
    return value


class TimeLimits(BaseModel):
    huruf: Seconds
    suku_kata: Seconds
    kata: Seconds
    kalimat: Seconds


class ChildPatch(ChildProfile):
    """Hanya isian yang dikirim yang diubah."""

    name: Annotated[str, AfterValidator(_name)] = ""
    time_limits: TimeLimits | None = None  # null = kembali ke bawaan
    arithmetic_time_limits: Annotated[dict[str, Seconds] | None, AfterValidator(_arithmetic_limits)] = None


class ItemResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    text: str
    result: Literal["lancar", "ragu", "belum"]
    repeats: list[Annotated[int, Field(ge=0, le=99)]] | None = None
    duration_ms: int | None = Field(default=None, ge=0, le=3_600_000)
    # Milidetik saat tiap bagian ditandai tepat; None = bagian itu tidak ditandai.
    checks: list[Annotated[int, Field(ge=0, le=3_600_000)] | None] | None = None
    undos: int | None = Field(default=None, ge=0, le=999)  # hitungan pengulangan yang dibatalkan


class AttemptIn(BaseModel):
    stage: int
    kind: Literal["latihan", "ujian"]
    lesson: str | None = None
    items: list[ItemResult] = Field(min_length=1, max_length=1000)  # latihan memuat bacaan ulang
    note: Annotated[str, AfterValidator(_note)] = ""


class AttemptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    stage: int
    kind: str
    lesson: str | None
    score: int
    passed: bool
    note: str
    created_at: datetime
    items: list[ItemResult]


class ArithmeticItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    a: int
    b: int
    answer: int = Field(ge=0, le=1000)
    duration_ms: int = Field(ge=0, le=3_600_000)
    form: Literal["hasil", "terbalik", "kanan", "kiri", "gambar", "cerita", "bersusun", "nama", "hitung", "urutan"] = "hasil"


class ArithmeticAttemptIn(BaseModel):
    topic: str
    stage: int
    section: int = 0
    kind: Literal["latihan", "ujian"]
    items: list[ArithmeticItem] = Field(min_length=1, max_length=1000)  # latihan memuat soal yang diulang


class ArithmeticAttemptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    topic: str
    stage: int
    section: int
    kind: str
    score: int
    passed: bool
    created_at: datetime
    items: list[ArithmeticItem]


class ArithmeticSaved(BaseModel):
    attempt: ArithmeticAttemptOut
    can_exam: bool
    next: dict[str, int] | None  # tahap dan bagian berikutnya bila sudah terbuka: {"stage": 1, "section": 2}
    next_stage: int | None  # tahap berikutnya bila sudah terbuka


class SchoolItemIn(BaseModel):
    id: str = Field(max_length=12)
    answer: str = Field(max_length=200)
    duration_ms: int = Field(ge=0, le=3_600_000)


class SchoolAttemptIn(BaseModel):
    grade: int
    subject: str
    kind: Literal["latihan", "tes", "semester"]
    number: int
    items: list[SchoolItemIn] = Field(min_length=1, max_length=1000)  # latihan memuat soal yang diulang


class SchoolItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    unit: int
    prompt: str
    picture: str | None
    answer: str
    right_answer: str
    duration_ms: int


class SchoolAttemptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    grade: int
    subject: str
    kind: str
    number: int
    score: int
    passed: bool
    created_at: datetime
    items: list[SchoolItemOut]


class SchoolSaved(BaseModel):
    attempt: SchoolAttemptOut
    band: str
    weak: list[str]  # bagian yang ada salahnya di sesi ini
    can_test: bool
    next_unit: int | None  # unit berikutnya bila sudah terbuka
    open_semester: int | None  # tes semester yang baru saja terbuka


class GameResultIn(BaseModel):
    level: int
    moves: list[Literal["atas", "bawah", "kiri", "kanan"]] | None = Field(default=None, min_length=1, max_length=500)  # kelinci
    answers: list[str] | None = Field(default=None, max_length=400)  # pola: jawaban pertama tiap soal. ketik: semua tombol yang ditekan tiap kata. cocok: nomor kartu yang dibuka
    duration_ms: int = Field(ge=0, le=3_600_000)  # dari tampil sampai selesai
    first_ms: int = Field(ge=0, le=3_600_000)  # dari tampil sampai tekanan atau jawaban pertama


PUZZLE_TYPES = ("pola", "beda", "banyak", "timbangan", "angka")  # jenis teka-teki Balap Logika dan Ular Tangga


class PuzzleTally(BaseModel):
    type: Literal["pola", "beda", "banyak", "timbangan", "angka"]
    right: int = Field(ge=0, le=500)
    total: int = Field(ge=1, le=500)


class FamilyGameIn(BaseModel):
    """Hasil satu permainan bersama, dari sisi anak."""

    opponent: Literal["ortu", "ayah", "ibu", "ayah+ibu", "bot"]
    level: Literal["mudah", "sedang", "sulit", "-"]  # "-": catur melawan Ayah atau Ibu, tanpa tingkat
    result: Literal["menang", "kalah", "seri"]
    rank: int = Field(ge=1, le=3)
    players: int = Field(ge=2, le=3)
    puzzles: list[PuzzleTally] = Field(default_factory=list, max_length=len(PUZZLE_TYPES))
    moves: int | None = Field(default=None, ge=0, le=2000)
    captured: int | None = Field(default=None, ge=0, le=39)  # nilai semua bidak lawan selain raja
    lost: int | None = Field(default=None, ge=0, le=39)
    hints: int | None = Field(default=None, ge=0, le=2000)
    undos: int | None = Field(default=None, ge=0, le=2000)
    duration_ms: int = Field(ge=0, le=24 * 3_600_000)
    think_ms: int | None = Field(default=None, ge=0, le=24 * 3_600_000)
    choices: int | None = Field(default=None, ge=0, le=2000)  # ludo
    good_choices: int | None = Field(default=None, ge=0, le=2000)
