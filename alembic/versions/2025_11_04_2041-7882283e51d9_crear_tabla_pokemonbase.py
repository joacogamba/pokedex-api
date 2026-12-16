"""crear tabla pokemonbase

Revision ID: 7882283e51d9
Revises: 3d115742ab8f
Create Date: 2025-11-04 20:41:34.040418

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7882283e51d9'
down_revision: Union[str, Sequence[str], None] = '3d115742ab8f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "pokemonbase",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("altura", sa.Float(), nullable=True),
        sa.Column("peso", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["id"], ["listarpokemonbase.id"]),
    )

def downgrade():
    op.drop_table("pokemonbase")
