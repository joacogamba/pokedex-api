"""crear tabla evolucionpokemon

Revision ID: ce80487a2e36
Revises: 7dc81a6dc6b5
Create Date: 2025-11-04 20:44:18.462455

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ce80487a2e36'
down_revision: Union[str, Sequence[str], None] = '7dc81a6dc6b5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "evolucionpokemon",
        sa.Column("pokemon_id", sa.Integer(), nullable=False),
        sa.Column("evolucion_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("pokemon_id", "evolucion_id"),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemonbase.id"]),
        sa.ForeignKeyConstraint(["evolucion_id"], ["listarpokemonbase.id"]),
    )
    op.create_index("ix_evolucion_evolucion_id", "evolucionpokemon", ["evolucion_id"])

def downgrade():
    op.drop_index("ix_evolucion_evolucion_id", table_name="evolucionpokemon")
    op.drop_table("evolucionpokemon")
