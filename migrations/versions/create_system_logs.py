"""Create system_logs table

Revision ID: create_system_logs
Revises: add_admin_shadow_ban
Create Date: 2026-02-02 20:05:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'create_system_logs'
down_revision = 'add_admin_shadow_ban'
branch_labels = None
depends_on = None


def upgrade():
    # Create system_logs table
    op.create_table('system_logs',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('endpoint', sa.String(length=255), nullable=False),
    sa.Column('method', sa.String(length=10), nullable=False),
    sa.Column('status_code', sa.Integer(), nullable=False),
    sa.Column('latency_ms', sa.Float(), nullable=False),
    sa.Column('timestamp', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    # Create index on timestamp for performance
    op.create_index('ix_system_logs_timestamp', 'system_logs', ['timestamp'])


def downgrade():
    # Drop index first
    op.drop_index('ix_system_logs_timestamp', table_name='system_logs')
    # Drop table
    op.drop_table('system_logs')