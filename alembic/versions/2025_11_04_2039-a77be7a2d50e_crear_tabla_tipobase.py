"""crear tabla tipobase

Revision ID: a77be7a2d50e
Revises: c7780928b720
Create Date: 2025-11-04 20:39:29.840651

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a77be7a2d50e'
down_revision: Union[str, Sequence[str], None] = 'c7780928b720'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "tipobase",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.Text(), nullable=False),
    )

def downgrade():
    op.drop_table("tipobase")
