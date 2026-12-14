"""jumlah pengulangan per suku kata atau kata"""

import sqlalchemy as sa
from alembic import op

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('attempt_items', sa.Column('repeats', sa.ARRAY(sa.Integer()), nullable=True))


def downgrade() -> None:
    op.drop_column('attempt_items', 'repeats')
