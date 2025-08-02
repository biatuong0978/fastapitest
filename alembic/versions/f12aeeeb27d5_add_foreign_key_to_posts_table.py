"""add foreign-key to posts table

Revision ID: f12aeeeb27d5
Revises: 04215f650ec0
Create Date: 2025-08-02 19:54:31.520611

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f12aeeeb27d5'
down_revision: Union[str, Sequence[str], None] = '04215f650ec0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "posts",
        sa.Column("author_id", sa.Integer(), nullable=False)
    )
    op.create_foreign_key(
        "post_users_fk", source_table="posts",
        referent_table="users", local_cols=["author_id"],
        remote_cols=["id"], ondelete="CASCADE"
    )
    pass


def downgrade() -> None:
    op.drop_constraint("post_user_fk", table_name="posts")
    op.drop_column("posts", "author_id")
    pass
