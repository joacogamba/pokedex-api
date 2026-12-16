"""crear tabla listarpokemonbase

Revision ID: c7780928b720
Revises: 
Create Date: 2025-11-04 20:38:57.400730

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c7780928b720'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "listarpokemonbase",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("imagen", sa.Text(), nullable=False),
        sa.Column("estadistica_total", sa.Integer(), nullable=False),
    )

def downgrade():
    op.drop_table("listarpokemonbase")
