from datetime import date, datetime

from sqlalchemy import ARRAY, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, func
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
    # Detik per tahap aritmatika: {"1": 10}. NULL = memakai DEFAULT_TIME_LIMITS di arithmetic.py.
    arithmetic_time_limits: Mapped[dict[str, int] | None] = mapped_column(JSONB(none_as_null=True))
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
    # Milidetik saat tiap bagian ditandai tepat, urut seperti di teks: ku-da -> [1800, 3100].
    # Bagian yang tidak ditandai berisi NULL. NULL seluruhnya = dicatat sebelum ada tanda ini.
    checks: Mapped[list[int | None] | None] = mapped_column(ARRAY(Integer))
    # Berapa kali hitungan pengulangan dibatalkan. NULL = dicatat sebelum ada hitungan ini.
    undos: Mapped[int | None]


class ArithmeticAttempt(Base):
    """Satu kali latihan atau ujian aritmatika."""

    __tablename__ = "arithmetic_attempts"
    __table_args__ = (
        CheckConstraint("kind IN ('latihan', 'ujian')", name="ck_arithmetic_attempt_kind"),
        CheckConstraint("score BETWEEN 0 AND 100", name="ck_arithmetic_attempt_score"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    child_id: Mapped[int] = mapped_column(ForeignKey("children.id", ondelete="CASCADE"), index=True)
    login_session_id: Mapped[int | None] = mapped_column(
        ForeignKey("login_sessions.id", ondelete="SET NULL")
    )
    topic: Mapped[str] = mapped_column(String(20))
    stage: Mapped[int]
    # Bagian dari tahap, lihat _section di arithmetic.py. 0 = tahap yang tidak dibagi, atau dari sebelum dibagi.
    section: Mapped[int] = mapped_column(server_default="0")
    kind: Mapped[str] = mapped_column(String(10))
    score: Mapped[int]
    passed: Mapped[bool]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items: Mapped[list["ArithmeticAnswer"]] = relationship(
        order_by="ArithmeticAnswer.id", cascade="all, delete-orphan", passive_deletes=True
    )


class ArithmeticAnswer(Base):
    """Satu jawaban anak. Benar atau salahnya dihitung dari a, b, bentuk soal, dan topiknya."""

    __tablename__ = "arithmetic_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(
        ForeignKey("arithmetic_attempts.id", ondelete="CASCADE"), index=True
    )
    a: Mapped[int]
    b: Mapped[int]
    answer: Mapped[int]
    duration_ms: Mapped[int]
    # Bentuk soal, lihat FORMS di arithmetic.py. Jawaban yang benar bergantung padanya.
    form: Mapped[str] = mapped_column(String(10), server_default="hasil")


class SchoolAttempt(Base):
    """Satu latihan, tes unit, atau tes semester pelajaran SD."""

    __tablename__ = "school_attempts"
    __table_args__ = (
        CheckConstraint("kind IN ('latihan', 'tes', 'semester')", name="ck_school_attempt_kind"),
        CheckConstraint("score BETWEEN 0 AND 100", name="ck_school_attempt_score"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    child_id: Mapped[int] = mapped_column(ForeignKey("children.id", ondelete="CASCADE"), index=True)
    login_session_id: Mapped[int | None] = mapped_column(
        ForeignKey("login_sessions.id", ondelete="SET NULL")
    )
    grade: Mapped[int]
    subject: Mapped[str] = mapped_column(String(20))
    kind: Mapped[str] = mapped_column(String(10))
    number: Mapped[int]  # nomor unit, atau nomor semester bila kind = semester
    score: Mapped[int]
    passed: Mapped[bool]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items: Mapped[list["SchoolAnswer"]] = relationship(
        order_by="SchoolAnswer.id", cascade="all, delete-orphan", passive_deletes=True
    )


class SchoolAnswer(Base):
    """Satu jawaban. Teks soalnya ikut disimpan supaya riwayat tetap benar bila materinya diubah."""

    __tablename__ = "school_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("school_attempts.id", ondelete="CASCADE"), index=True)
    unit: Mapped[int]
    skill: Mapped[int]  # urutan bagian di dalam unit, mulai dari 0
    prompt: Mapped[str] = mapped_column(Text)
    picture: Mapped[str | None] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    right_answer: Mapped[str] = mapped_column(Text)
    duration_ms: Mapped[int]


class ReadingLesson(Base):
    """Satu bagian latihan membaca yang materinya disimpan di database (lihat reading_bank.py)."""

    __tablename__ = "reading_lessons"
    __table_args__ = (UniqueConstraint("stage", "code", name="uq_reading_lesson_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    stage: Mapped[int]
    code: Mapped[str] = mapped_column(String(30))  # dipakai sebagai Attempt.lesson
    title: Mapped[str] = mapped_column(String(100))
    section: Mapped[str] = mapped_column(String(50))  # pengelompokan di layar, misalnya "Vokal a"
    position: Mapped[int]

    items: Mapped[list["ReadingItem"]] = relationship(
        order_by="ReadingItem.position", cascade="all, delete-orphan", passive_deletes=True
    )


class ReadingItem(Base):
    """Satu materi bacaan. Teksnya unik di dalam satu tahap karena menjadi kunci catatan kelancaran."""

    __tablename__ = "reading_items"
    __table_args__ = (UniqueConstraint("stage", "text", name="uq_reading_item_text"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("reading_lessons.id", ondelete="CASCADE"), index=True)
    stage: Mapped[int]
    text: Mapped[str] = mapped_column(String(100))
    position: Mapped[int]
    # Untuk pemanasan tahap imbuhan: kata dasar (ba-ca) dan imbuhannya (me-). NULL = tidak ada.
    base: Mapped[str | None] = mapped_column(String(100))
    affix: Mapped[str | None] = mapped_column(String(20))


class GameResult(Base):
    """Satu level permainan yang berhasil diselesaikan. Programnya sudah dijalankan ulang di server."""

    __tablename__ = "game_results"
    __table_args__ = (CheckConstraint("stars BETWEEN 1 AND 3", name="ck_game_result_stars"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    child_id: Mapped[int] = mapped_column(ForeignKey("children.id", ondelete="CASCADE"), index=True)
    login_session_id: Mapped[int | None] = mapped_column(
        ForeignKey("login_sessions.id", ondelete="SET NULL")
    )
    game: Mapped[str] = mapped_column(String(20))
    level: Mapped[int]
    # kelinci: tekanan panah, langkah tercepat, dan tabrakan. pola: soal, soal, dan jawaban pertama yang salah.
    # ketik: tekanan tombol, banyaknya huruf, dan huruf yang salah.
    blocks: Mapped[int]
    par: Mapped[int | None]
    mistakes: Mapped[int | None]
    duration_ms: Mapped[int | None]  # dari level tampil sampai selesai
    first_ms: Mapped[int | None]  # waktu berpikir sebelum tekanan atau jawaban pertama
    stars: Mapped[int]
    # Tangkap fokus: {"hits", "misses", "false_taps", "rt_ms", "rt_sd_ms"}. Kosong untuk permainan lain.
    detail: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class FamilyGame(Base):
    """
    Satu permainan bersama yang selesai: Balap Logika, Ular Tangga Pintar, atau Catur Pintar.
    Dimainkan di layar FE bersama orang tua atau bot, jadi hasilnya dicatat apa adanya dari FE.
    """

    __tablename__ = "family_games"
    __table_args__ = (
        CheckConstraint("result IN ('menang', 'kalah', 'seri')", name="ck_family_game_result"),
        CheckConstraint("rank BETWEEN 1 AND 3 AND players BETWEEN 2 AND 3", name="ck_family_game_rank"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    child_id: Mapped[int] = mapped_column(ForeignKey("children.id", ondelete="CASCADE"), index=True)
    login_session_id: Mapped[int | None] = mapped_column(ForeignKey("login_sessions.id", ondelete="SET NULL"))
    game: Mapped[str] = mapped_column(String(20))  # balap, ular, catur, ludo
    opponent: Mapped[str] = mapped_column(String(20))  # ayah, ibu, ayah+ibu, ortu, bot
    level: Mapped[str] = mapped_column(String(10))  # tingkat soal anak, atau tingkat bot catur
    result: Mapped[str] = mapped_column(String(10))  # dari sisi anak
    rank: Mapped[int]  # juara ke berapa anak
    players: Mapped[int]
    # Teka-teki yang dijawab anak: {jenis: [benar, semua]}. Kosong untuk catur.
    puzzles: Mapped[dict[str, list[int]]] = mapped_column(JSONB, default=dict)
    # Catur dan ludo: langkah anak; bidak lawan yang dimakan dan bidak anak yang hilang (catur: nilainya,
    # pion 1 … menteri 9; ludo: banyaknya pion),
    # berapa kali minta saran, dan berapa kali membatalkan langkah. Kosong untuk permainan lain.
    moves: Mapped[int | None]
    captured: Mapped[int | None]
    lost: Mapped[int | None]
    hints: Mapped[int | None]
    undos: Mapped[int | None]
    duration_ms: Mapped[int]  # dari mulai sampai selesai
    think_ms: Mapped[int | None]  # catur: jumlah waktu anak berpikir di gilirannya
    # Ludo: giliran anak yang punya lebih dari satu pilihan pion, dan berapa yang dipilih dengan tepat.
    choices: Mapped[int | None]
    good_choices: Mapped[int | None]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
