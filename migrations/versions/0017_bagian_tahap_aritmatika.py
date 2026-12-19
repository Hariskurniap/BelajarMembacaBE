"""bagian dalam tahap aritmatika: penjumlahan tahap 1 dibagi menjadi angka, gambar, cerita, angka yang hilang"""

import sqlalchemy as sa
from alembic import op

revision = '0017'
down_revision = '0016'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('arithmetic_attempts', sa.Column('section', sa.Integer(), server_default='0', nullable=False))


def downgrade() -> None:
    op.drop_column('arithmetic_attempts', 'section')
