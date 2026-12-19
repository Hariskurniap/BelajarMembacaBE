"""kata dasar dan imbuhan tiap materi, untuk pemanasan tahap 4"""

import sqlalchemy as sa
from alembic import op

from app.reading_bank import affix_lessons, seed

revision = '0014'
down_revision = '0013'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('reading_items', sa.Column('base', sa.String(length=100), nullable=True))
    op.add_column('reading_items', sa.Column('affix', sa.String(length=20), nullable=True))
    seed(op.get_bind(), 4, affix_lessons)  # tahap imbuhan; menjadi tahap 5 di 0015


def downgrade() -> None:
    op.drop_column('reading_items', 'affix')
    op.drop_column('reading_items', 'base')
