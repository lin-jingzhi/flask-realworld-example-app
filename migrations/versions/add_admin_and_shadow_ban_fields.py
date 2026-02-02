"""Add admin and shadow ban fields to users table

Revision ID: add_admin_shadow_ban
Revises: e769691f1cef
Create Date: 2026-02-02 20:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_admin_shadow_ban'
down_revision = 'e769691f1cef'
branch_labels = None
depends_on = None


def upgrade():
    # Add is_shadow_banned column with default False
    op.add_column('users', sa.Column('is_shadow_banned', sa.Boolean(), nullable=False, server_default='false'))
    # Add is_admin column with default False
    op.add_column('users', sa.Column('is_admin', sa.Boolean(), nullable=False, server_default='false'))


def downgrade():
    # Remove the columns in reverse order
    op.drop_column('users', 'is_admin')
    op.drop_column('users', 'is_shadow_banned')