"""create admin login throttles

Revision ID: e2a7c3d4910b
Revises: c61d2a93f8b4
"""

from alembic import op
import sqlalchemy as sa

revision = "e2a7c3d4910b"
down_revision = "c61d2a93f8b4"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "admin_login_throttles",
        sa.Column("username_hash", sa.String(length=64), primary_key=True),
        sa.Column("failed_count", sa.Integer(), nullable=False),
        sa.Column("window_started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("blocked_until", sa.DateTime(timezone=True)),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_admin_login_throttles_updated_at", "admin_login_throttles", ["updated_at"])


def downgrade() -> None:
    op.drop_index("ix_admin_login_throttles_updated_at", table_name="admin_login_throttles")
    op.drop_table("admin_login_throttles")
