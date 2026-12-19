"""latihan dan ujian aritmatika"""

import sqlalchemy as sa
from alembic import op

revision = '0008'
down_revision = '0007'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'arithmetic_attempts',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('child_id', sa.Integer(), sa.ForeignKey('children.id', ondelete='CASCADE'), nullable=False),
        sa.Column('login_session_id', sa.Integer(), sa.ForeignKey('login_sessions.id', ondelete='SET NULL'), nullable=True),
        sa.Column('topic', sa.String(length=20), nullable=False),
        sa.Column('stage', sa.Integer(), nullable=False),
        sa.Column('kind', sa.String(length=10), nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('passed', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("kind IN ('latihan', 'ujian')", name='ck_arithmetic_attempt_kind'),
        sa.CheckConstraint('score BETWEEN 0 AND 100', name='ck_arithmetic_attempt_score'),
    )
    op.create_index('ix_arithmetic_attempts_child_id', 'arithmetic_attempts', ['child_id'])
    op.create_table(
        'arithmetic_answers',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('attempt_id', sa.Integer(), sa.ForeignKey('arithmetic_attempts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('a', sa.Integer(), nullable=False),
        sa.Column('b', sa.Integer(), nullable=False),
        sa.Column('answer', sa.Integer(), nullable=False),
        sa.Column('duration_ms', sa.Integer(), nullable=False),
    )
    op.create_index('ix_arithmetic_answers_attempt_id', 'arithmetic_answers', ['attempt_id'])


def downgrade() -> None:
    op.drop_table('arithmetic_answers')
    op.drop_table('arithmetic_attempts')
