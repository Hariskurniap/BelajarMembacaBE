"""latihan dan tes pelajaran SD kelas 1-3"""

import sqlalchemy as sa
from alembic import op

revision = '0010'
down_revision = '0009'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'school_attempts',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('child_id', sa.Integer(), sa.ForeignKey('children.id', ondelete='CASCADE'), nullable=False),
        sa.Column('login_session_id', sa.Integer(), sa.ForeignKey('login_sessions.id', ondelete='SET NULL'), nullable=True),
        sa.Column('grade', sa.Integer(), nullable=False),
        sa.Column('subject', sa.String(length=20), nullable=False),
        sa.Column('kind', sa.String(length=10), nullable=False),
        sa.Column('number', sa.Integer(), nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('passed', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("kind IN ('latihan', 'tes', 'semester')", name='ck_school_attempt_kind'),
        sa.CheckConstraint('score BETWEEN 0 AND 100', name='ck_school_attempt_score'),
    )
    op.create_index('ix_school_attempts_child_id', 'school_attempts', ['child_id'])
    op.create_table(
        'school_answers',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('attempt_id', sa.Integer(), sa.ForeignKey('school_attempts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('unit', sa.Integer(), nullable=False),
        sa.Column('skill', sa.Integer(), nullable=False),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('picture', sa.Text(), nullable=True),
        sa.Column('answer', sa.Text(), nullable=False),
        sa.Column('right_answer', sa.Text(), nullable=False),
        sa.Column('duration_ms', sa.Integer(), nullable=False),
    )
    op.create_index('ix_school_answers_attempt_id', 'school_answers', ['attempt_id'])


def downgrade() -> None:
    op.drop_table('school_answers')
    op.drop_table('school_attempts')
