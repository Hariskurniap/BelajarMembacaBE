"""waktu tanda tepat per bagian dan jumlah pembatalan hitungan"""

import sqlalchemy as sa
from alembic import op

revision = '0011'
down_revision = '0010'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('attempt_items', sa.Column('checks', sa.ARRAY(sa.Integer()), nullable=True))
    op.add_column('attempt_items', sa.Column('undos', sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column('attempt_items', 'undos')
    op.drop_column('attempt_items', 'checks')
