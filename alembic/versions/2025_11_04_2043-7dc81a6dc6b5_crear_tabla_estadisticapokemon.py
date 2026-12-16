"""crear tabla estadisticapokemon

Revision ID: 7dc81a6dc6b5
Revises: 64d58884a0a0
Create Date: 2025-11-04 20:43:25.940967

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7dc81a6dc6b5'
down_revision: Union[str, Sequence[str], None] = '64d58884a0a0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "estadisticapokemon",
        sa.Column("pokemon_id", sa.Integer(), primary_key=True),
        sa.Column("ataque", sa.Integer(), nullable=False),
        sa.Column("defensa", sa.Integer(), nullable=False),
        sa.Column("ataque_especial", sa.Integer(), nullable=False),
        sa.Column("defensa_especial", sa.Integer(), nullable=False),
        sa.Column("puntos_de_golpe", sa.Integer(), nullable=False),
        sa.Column("velocidad", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemonbase.id"]),
    )

def downgrade():
    op.drop_table("estadisticapokemon")
