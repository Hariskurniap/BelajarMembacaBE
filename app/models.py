from datetime import date, datetime

from sqlalchemy import ARRAY, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    """Akun orang tua."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class LoginSession(Base):
    """Satu baris per login. Yang disimpan hanya hash dari token cookie."""

    __tablename__ = "login_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Child(Base):
    __tablename__ = "children"
    __table_args__ = (
        CheckConstraint("gender IN ('laki-laki', 'perempuan')", name="ck_child_gender"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(50))
    # Selalu tanggal 1: yang dikumpulkan hanya bulan dan tahun lahir, demi pelindungan data anak.
    birth_month: Mapped[date | None] = mapped_column(Date)
    gender: Mapped[str | None] = mapped_column(String(10))
    # Detik per jenis materi. NULL = memakai DEFAULT_TIME_LIMITS di curriculum.py.
    time_limits: Mapped[dict[str, int] | None] = mapped_column(JSONB(none_as_null=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Attempt(Base):
    """Satu kali latihan atau ujian yang sudah dinilai orang tua."""

    __tablename__ = "attempts"
    __table_args__ = (
        CheckConstraint("kind IN ('latihan', 'ujian')", name="ck_attempt_kind"),
        CheckConstraint("score BETWEEN 0 AND 100", name="ck_attempt_score"),
        Index("ix_attempts_child_created", "child_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    child_id: Mapped[int] = mapped_column(ForeignKey("children.id", ondelete="CASCADE"))
    # Login tempat hasil ini dicatat.
    login_session_id: Mapped[int | None] = mapped_column(
        ForeignKey("login_sessions.id", ondelete="SET NULL")
    )
    stage: Mapped[int]
    kind: Mapped[str] = mapped_column(String(10))
    lesson: Mapped[str | None] = mapped_column(String(30))
    score: Mapped[int]
    passed: Mapped[bool]
    note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items: Mapped[list["AttemptItem"]] = relationship(
        order_by="AttemptItem.id", cascade="all, delete-orphan", passive_deletes=True
    )


class AttemptItem(Base):
    """Penilaian untuk satu huruf, suku kata, kata, atau kalimat."""

    __tablename__ = "attempt_items"
    __table_args__ = (
        CheckConstraint("result IN ('lancar', 'ragu', 'belum')", name="ck_item_result"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(
        ForeignKey("attempts.id", ondelete="CASCADE"), index=True
    )
    text: Mapped[str] = mapped_column(String(100))
    result: Mapped[str] = mapped_column(String(10))
    # Berapa kali tiap bagian diulang, urut seperti di teks: ku-da -> [2, 0].
    # NULL = dicatat sebelum ada hitungan ini.
    repeats: Mapped[list[int] | None] = mapped_column(ARRAY(Integer))
    # Dari materi muncul di layar sampai dinilai. NULL = dicatat sebelum ada hitungan ini.
    duration_ms: Mapped[int | None]
