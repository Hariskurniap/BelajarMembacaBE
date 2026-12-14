from alembic import context

from app import models  # noqa: F401  (mendaftarkan tabel)
from app.database import Base, engine

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        # Kunci ini mencegah dua proses menjalankan migrasi bersamaan.
        connection.exec_driver_sql("SELECT pg_advisory_xact_lock(20261213)")
        context.run_migrations()
