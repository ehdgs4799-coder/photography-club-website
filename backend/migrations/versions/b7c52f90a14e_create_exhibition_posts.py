"""create exhibition posts, artists and photos

Revision ID: b7c52f90a14e
Revises: a84f0c21e6d3
"""

from alembic import op
import sqlalchemy as sa

revision = "b7c52f90a14e"
down_revision = "a84f0c21e6d3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "exhibition_posts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("summary", sa.Text()),
        sa.Column("period", sa.String(length=200)),
        sa.Column("venue", sa.String(length=200)),
        sa.Column("is_published", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_index("ix_exhibition_posts_public", "exhibition_posts", ["is_published", "published_at"])
    op.create_table(
        "exhibition_artists",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("post_id", sa.Integer(), sa.ForeignKey("exhibition_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("cohort", sa.String(length=100), nullable=False),
        sa.Column("artist", sa.String(length=100), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
    )
    op.create_index("ix_exhibition_artists_post_id", "exhibition_artists", ["post_id"])
    op.create_table(
        "exhibition_photos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("artist_id", sa.Integer(), sa.ForeignKey("exhibition_artists.id", ondelete="CASCADE"), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("src", sa.String(length=2048), nullable=False),
        sa.Column("alt", sa.String(length=300), nullable=False),
    )
    op.create_index("ix_exhibition_photos_artist_id", "exhibition_photos", ["artist_id"])


def downgrade() -> None:
    op.drop_index("ix_exhibition_photos_artist_id", table_name="exhibition_photos")
    op.drop_table("exhibition_photos")
    op.drop_index("ix_exhibition_artists_post_id", table_name="exhibition_artists")
    op.drop_table("exhibition_artists")
    op.drop_index("ix_exhibition_posts_public", table_name="exhibition_posts")
    op.drop_table("exhibition_posts")
