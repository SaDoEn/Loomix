"""media visibility and circle members

Revision ID: 4f2c9d1e7a3b
Revises: 77b171170fbe
Create Date: 2026-12-16 14:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "4f2c9d1e7a3b"
down_revision: Union[str, Sequence[str], None] = "77b171170fbe"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

visibility_enum = sa.Enum("PUBLIC", "CIRCLE", "PRIVATE", name="visibility")


def upgrade() -> None:
    visibility_enum.create(op.get_bind())
    op.add_column(
        "media",
        sa.Column("visibility", visibility_enum, nullable=False, server_default="PUBLIC"),
    )
    op.execute("UPDATE media SET visibility = 'CIRCLE' WHERE is_close_friends IS TRUE")
    op.execute("UPDATE media SET visibility = 'PRIVATE' WHERE is_private IS TRUE")
    op.drop_column("media", "is_private")
    op.drop_column("media", "is_close_friends")

    op.rename_table("close_friends", "circle_members")
    op.alter_column("circle_members", "user_id", new_column_name="owner_id")
    op.alter_column("circle_members", "friend_id", new_column_name="member_id")
    op.execute("ALTER TABLE circle_members RENAME CONSTRAINT _user_close_friend_uc TO uq_circle_owner_member")
    op.execute("ALTER INDEX ix_close_friends_id RENAME TO ix_circle_members_id")

    op.drop_column("subscriptions", "is_close_friend")


def downgrade() -> None:
    op.add_column(
        "subscriptions",
        sa.Column("is_close_friend", sa.Boolean(), nullable=False, server_default=sa.false()),
    )

    op.execute("ALTER INDEX ix_circle_members_id RENAME TO ix_close_friends_id")
    op.execute("ALTER TABLE circle_members RENAME CONSTRAINT uq_circle_owner_member TO _user_close_friend_uc")
    op.alter_column("circle_members", "member_id", new_column_name="friend_id")
    op.alter_column("circle_members", "owner_id", new_column_name="user_id")
    op.rename_table("circle_members", "close_friends")

    op.add_column("media", sa.Column("is_private", sa.Boolean(), nullable=True))
    op.add_column("media", sa.Column("is_close_friends", sa.Boolean(), nullable=True))
    op.execute(
        "UPDATE media SET is_private = (visibility = 'PRIVATE'), "
        "is_close_friends = (visibility = 'CIRCLE')"
    )
    op.drop_column("media", "visibility")
    visibility_enum.drop(op.get_bind())
