"""crear tabla pokemonmovimientointermedia

Revision ID: 28ebbc78abfe
Revises: a7513816501a
Create Date: 2025-11-04 20:45:27.462081

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '28ebbc78abfe'
down_revision: Union[str, Sequence[str], None] = 'a7513816501a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "pokemonmovimientointermedia",
        sa.Column("pokemon_id", sa.Integer(), nullable=False),
        sa.Column("movimiento_id", sa.Integer(), nullable=False),
        sa.Column("metodo_aprendizaje", sa.Text(), nullable=False),
        sa.Column("nivel", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("pokemon_id", "movimiento_id"),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemonbase.id"]),
        sa.ForeignKeyConstraint(["movimiento_id"], ["movimientobase.id"]),
    )
    op.create_index(
        "ix_pokemov_movimiento_id",
        "pokemonmovimientointermedia",
        ["movimiento_id"]
    )

def downgrade():
    op.drop_index("ix_pokemov_movimiento_id", table_name="pokemonmovimientointermedia")
    op.drop_table("pokemonmovimientointermedia")
