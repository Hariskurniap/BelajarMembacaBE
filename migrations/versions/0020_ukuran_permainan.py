"""permainan: langkah tercepat, kesalahan, dan waktu untuk melihat perkembangan logika"""

import sqlalchemy as sa
from alembic import op

revision = '0020'
down_revision = '0019'
branch_labels = None
depends_on = None


def upgrade() -> None:
    for name in ('par', 'mistakes', 'duration_ms', 'first_ms'):
        op.add_column('game_results', sa.Column(name, sa.Integer(), nullable=True))


def downgrade() -> None:
    for name in ('first_ms', 'duration_ms', 'mistakes', 'par'):
        op.drop_column('game_results', name)
