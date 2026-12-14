"""bulan lahir dan jenis kelamin anak"""

import sqlalchemy as sa
from alembic import op

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('children', sa.Column('birth_month', sa.Date(), nullable=True))
    op.add_column('children', sa.Column('gender', sa.String(length=10), nullable=True))
    op.create_check_constraint('ck_child_gender', 'children', "gender IN ('laki-laki', 'perempuan')")


def downgrade() -> None:
    op.drop_constraint('ck_child_gender', 'children', type_='check')
    op.drop_column('children', 'gender')
    op.drop_column('children', 'birth_month')
