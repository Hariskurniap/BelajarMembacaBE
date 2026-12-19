"""bentuk soal aritmatika: 3 + 2 = ?, 3 + ? = 5, soal cerita, dan lainnya"""

import sqlalchemy as sa
from alembic import op

revision = '0016'
down_revision = '0015'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('arithmetic_answers', sa.Column('form', sa.String(length=10), server_default='hasil', nullable=False))


def downgrade() -> None:
    op.drop_column('arithmetic_answers', 'form')
