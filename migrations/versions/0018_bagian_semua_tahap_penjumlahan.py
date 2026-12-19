"""semua tahap penjumlahan memakai lima bagian; bersusun di tahap 6 sampai 8 pindah dari bagian 2 ke bagian 5"""

from alembic import op
from sqlalchemy import text

revision = '0018'
down_revision = '0017'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.get_bind().execute(text(
        "UPDATE arithmetic_attempts SET section = 5 WHERE topic = 'penjumlahan' AND stage IN (6, 7, 8) AND section = 2"
    ))


def downgrade() -> None:
    op.get_bind().execute(text(
        "UPDATE arithmetic_attempts SET section = 2 WHERE topic = 'penjumlahan' AND stage IN (6, 7, 8) AND section = 5"
    ))
