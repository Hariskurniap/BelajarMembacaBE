"""tahap 5 baru (akhiran ng dan imbuhan): riwayat tahap 5 dan 6 lama menjadi 6 dan 7"""

from alembic import op

revision = '0007'
down_revision = '0006'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE attempts SET stage = stage + 1 WHERE stage >= 5")


def downgrade() -> None:
    # Tahap 5 tidak ada di versi lama, jadi riwayatnya ikut dihapus.
    op.execute("DELETE FROM attempts WHERE stage = 5")
    op.execute("UPDATE attempts SET stage = stage - 1 WHERE stage > 5")
