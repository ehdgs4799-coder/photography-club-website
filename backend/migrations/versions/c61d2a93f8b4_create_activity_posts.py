"""create activity posts and photos

Revision ID: c61d2a93f8b4
Revises: b7c52f90a14e
"""

from alembic import op
import sqlalchemy as sa

revision = "c61d2a93f8b4"
down_revision = "b7c52f90a14e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "activity_posts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("summary", sa.Text()),
        sa.Column("is_published", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_index("ix_activity_posts_public", "activity_posts", ["is_published", "published_at"])
    op.create_table(
        "activity_photos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("post_id", sa.Integer(), sa.ForeignKey("activity_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("src", sa.String(length=2048), nullable=False),
        sa.Column("alt", sa.String(length=300), nullable=False),
    )
    op.create_index("ix_activity_photos_post_id", "activity_photos", ["post_id"])


def downgrade() -> None:
    op.drop_index("ix_activity_photos_post_id", table_name="activity_photos")
    op.drop_table("activity_photos")
    op.drop_index("ix_activity_posts_public", table_name="activity_posts")
    op.drop_table("activity_posts")
