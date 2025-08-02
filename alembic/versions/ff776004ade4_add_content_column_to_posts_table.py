"""add content column to posts table

Revision ID: ff776004ade4
Revises: 9433099c1535
Create Date: 2025-08-02 19:40:29.441052

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ff776004ade4'
down_revision: Union[str, Sequence[str], None] = '9433099c1535'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "posts",
        sa.Column("content", sa.String(), nullable=False))
    pass


def downgrade() -> None:
    op.drop_column("posts", "content")
    pass
