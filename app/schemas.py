import re
from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field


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


class TimeLimits(BaseModel):
    huruf: Seconds
    suku_kata: Seconds
    kata: Seconds
    kalimat: Seconds


class ChildPatch(ChildProfile):
    """Hanya isian yang dikirim yang diubah."""

    name: Annotated[str, AfterValidator(_name)] = ""
    time_limits: TimeLimits | None = None  # null = kembali ke bawaan


class ItemResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    text: str
    result: Literal["lancar", "ragu", "belum"]
    repeats: list[Annotated[int, Field(ge=0, le=99)]] | None = None
    duration_ms: int | None = Field(default=None, ge=0, le=3_600_000)


class AttemptIn(BaseModel):
    stage: int
    kind: Literal["latihan", "ujian"]
    lesson: str | None = None
    items: list[ItemResult] = Field(min_length=1, max_length=200)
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
