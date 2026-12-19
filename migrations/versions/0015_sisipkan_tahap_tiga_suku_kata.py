"""sisipkan tahap 4 tiga suku kata; tahap 4 sampai 7 yang lama menjadi 5 sampai 8"""

from alembic import op
from sqlalchemy import text

from app.reading_bank import seed, three_syllable_lessons

revision = '0015'
down_revision = '0014'
branch_labels = None
depends_on = None

TABLES = ("attempts", "reading_lessons", "reading_items")


def upgrade() -> None:
    conn = op.get_bind()
    for table in TABLES:
        conn.execute(text(f"UPDATE {table} SET stage = stage + 1 WHERE stage >= 4"))
    seed(conn, 4, three_syllable_lessons)


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(text("DELETE FROM attempts WHERE stage = 4"))
    conn.execute(text("DELETE FROM reading_lessons WHERE stage = 4"))
    for table in TABLES:
        conn.execute(text(f"UPDATE {table} SET stage = stage - 1 WHERE stage >= 5"))
