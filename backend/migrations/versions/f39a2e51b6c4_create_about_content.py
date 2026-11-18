"""create editable about activities and officer profiles

Revision ID: f39a2e51b6c4
Revises: e2a7c3d4910b
"""

from alembic import op
import sqlalchemy as sa

revision = "f39a2e51b6c4"
down_revision = "e2a7c3d4910b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "about_activities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
    )
    op.create_table(
        "officer_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("role", sa.String(length=100), nullable=False),
        sa.Column("term", sa.String(length=100), nullable=False),
        sa.Column("introduction", sa.Text(), nullable=False),
        sa.Column("photo_src", sa.String(length=2048)),
    )


def downgrade() -> None:
    op.drop_table("officer_profiles")
    op.drop_table("about_activities")
