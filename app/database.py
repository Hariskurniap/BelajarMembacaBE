import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL belum diisi. Salin .env.example menjadi .env terlebih dahulu.")

# Membuka koneksi Postgres mahal (di Windows sekitar 300 ms, karena tiap koneksi menjadi proses baru),
# jadi koneksi dipakai ulang dan disiapkan sejak awal (lihat warm_up_pool).
POOL_SIZE = 10
engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=POOL_SIZE, max_overflow=10)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def warm_up_pool() -> None:
    """Buka semua koneksi pool sekarang, supaya halaman pertama yang memuat beberapa data sekaligus tidak menunggu."""
    with ThreadPoolExecutor(POOL_SIZE) as pool:
        connections = list(pool.map(lambda _: engine.connect(), range(POOL_SIZE)))
    for conn in connections:
        conn.close()


class Base(DeclarativeBase):
    pass


def create_database_if_missing() -> None:
    url = make_url(DATABASE_URL)
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conn:
            exists = conn.scalar(
                text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": url.database}
            )
            if not exists:
                quoted = admin.dialect.identifier_preparer.quote_identifier(url.database)
                conn.execute(text(f"CREATE DATABASE {quoted}"))
    finally:
        admin.dispose()


def get_db():
    with SessionLocal() as db:
        yield db
