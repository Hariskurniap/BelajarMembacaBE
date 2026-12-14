"""Migrasi database. `migrate()` dipanggil otomatis setiap backend dinyalakan."""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from .database import create_database_if_missing, engine

FIRST_REVISION = "0001"


def _config() -> Config:
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).resolve().parent.parent / "migrations"))
    return config


def migrate() -> None:
    create_database_if_missing()
    with engine.connect() as conn:
        tables = inspect(conn).get_table_names()
    if "users" in tables and "alembic_version" not in tables:
        # Tabel sudah dibuat sebelum ada migrasi: cukup catat versinya.
        command.stamp(_config(), FIRST_REVISION)
    command.upgrade(_config(), "head")


def make_migration(message: str) -> None:
    """Bandingkan models.py dengan database, lalu tulis file migrasi baru."""
    migrate()
    versions = Path(__file__).resolve().parent.parent / "migrations" / "versions"
    number = len(list(versions.glob("*.py"))) + 1
    command.revision(_config(), message, autogenerate=True, rev_id=f"{number:04d}")
