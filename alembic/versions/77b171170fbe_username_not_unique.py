"""username not unique

Revision ID: 77b171170fbe
Revises: 0ed42fd63a9e
Create Date: 2026-12-03 14:22:20.205788

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '77b171170fbe'
down_revision: Union[str, Sequence[str], None] = '0ed42fd63a9e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index('ix_users_username', table_name='users')
    op.create_index('ix_users_username', 'users', ['username'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_users_username', table_name='users')
    op.create_index('ix_users_username', 'users', ['username'], unique=True)
