"""crear tabla equipobase

Revision ID: 08bf388da5cc
Revises: 28ebbc78abfe
Create Date: 2025-11-04 20:52:06.414367

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '08bf388da5cc'
down_revision: Union[str, Sequence[str], None] = '28ebbc78abfe'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "equipobase",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("nombre", sa.String(), nullable=False),
    )

def downgrade():
    op.drop_table("equipobase")
