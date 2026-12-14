"""username menjadi email"""

import sqlalchemy as sa
from alembic import op

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column('users', 'username', new_column_name='email', existing_type=sa.String(30), type_=sa.String(254))
    op.execute('ALTER TABLE users RENAME CONSTRAINT users_username_key TO users_email_key')


def downgrade() -> None:
    op.execute('ALTER TABLE users RENAME CONSTRAINT users_email_key TO users_username_key')
    op.alter_column('users', 'email', new_column_name='username', existing_type=sa.String(254), type_=sa.String(30))
