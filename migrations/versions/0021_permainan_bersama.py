"""permainan bersama: Balap Logika, Ular Tangga Pintar, dan Catur Pintar"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = '0021'
down_revision = '0020'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'family_games',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('child_id', sa.Integer(), nullable=False),
        sa.Column('login_session_id', sa.Integer(), nullable=True),
        sa.Column('game', sa.String(length=20), nullable=False),
        sa.Column('opponent', sa.String(length=20), nullable=False),
        sa.Column('level', sa.String(length=10), nullable=False),
        sa.Column('result', sa.String(length=10), nullable=False),
        sa.Column('rank', sa.Integer(), nullable=False),
        sa.Column('players', sa.Integer(), nullable=False),
        sa.Column('puzzles', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('moves', sa.Integer(), nullable=True),
        sa.Column('captured', sa.Integer(), nullable=True),
        sa.Column('lost', sa.Integer(), nullable=True),
        sa.Column('hints', sa.Integer(), nullable=True),
        sa.Column('undos', sa.Integer(), nullable=True),
        sa.Column('duration_ms', sa.Integer(), nullable=False),
        sa.Column('think_ms', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("result IN ('menang', 'kalah', 'seri')", name='ck_family_game_result'),
        sa.CheckConstraint('rank BETWEEN 1 AND 3 AND players BETWEEN 2 AND 3', name='ck_family_game_rank'),
        sa.ForeignKeyConstraint(['child_id'], ['children.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['login_session_id'], ['login_sessions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_family_games_child_id', 'family_games', ['child_id'])


def downgrade() -> None:
    op.drop_index('ix_family_games_child_id', table_name='family_games')
    op.drop_table('family_games')
