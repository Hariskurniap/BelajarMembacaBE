"""tahap 4 menjadi imbuhan: awalan, sisipan, akhiran, konfiks, disimpan di bank soal"""

from alembic import op
from sqlalchemy import text

revision = '0013'
down_revision = '0012'
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass  # diisi di 0014, setelah kolom kata dasar dan imbuhan ada


def downgrade() -> None:
    op.get_bind().execute(text("DELETE FROM reading_lessons WHERE stage = 4"))
