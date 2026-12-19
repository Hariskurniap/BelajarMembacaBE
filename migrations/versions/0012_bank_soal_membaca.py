"""bank soal membaca di database, diisi kombinasi semua vokal dan konsonan untuk tahap 3"""

import sqlalchemy as sa
from alembic import op

from app.reading_bank import seed, stage_3_lessons

revision = '0012'
down_revision = '0011'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'reading_lessons',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('stage', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=30), nullable=False),
        sa.Column('title', sa.String(length=100), nullable=False),
        sa.Column('section', sa.String(length=50), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('stage', 'code', name='uq_reading_lesson_code'),
    )
    op.create_table(
        'reading_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lesson_id', sa.Integer(), nullable=False),
        sa.Column('stage', sa.Integer(), nullable=False),
        sa.Column('text', sa.String(length=100), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['lesson_id'], ['reading_lessons.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('stage', 'text', name='uq_reading_item_text'),
    )
    op.create_index(op.f('ix_reading_items_lesson_id'), 'reading_items', ['lesson_id'], unique=False)
    seed(op.get_bind(), 3, stage_3_lessons)


def downgrade() -> None:
    op.drop_index(op.f('ix_reading_items_lesson_id'), table_name='reading_items')
    op.drop_table('reading_items')
    op.drop_table('reading_lessons')
