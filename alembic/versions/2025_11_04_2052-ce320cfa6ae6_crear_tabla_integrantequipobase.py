"""crear tabla integrantequipobase

Revision ID: ce320cfa6ae6
Revises: 08bf388da5cc
Create Date: 2025-11-04 20:52:46.975754

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ce320cfa6ae6'
down_revision: Union[str, Sequence[str], None] = '08bf388da5cc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "integranteequipobase",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("apodo", sa.String(), nullable=False),

        sa.Column("equipo_id", sa.Integer(), nullable=False),
        sa.Column("pokemon_id", sa.Integer(), nullable=False),

        sa.ForeignKeyConstraint(["equipo_id"], ["equipobase.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemonbase.id"]),
    )
    op.create_index("ix_integrante_equipo_id", "integranteequipobase", ["equipo_id"])
    op.create_index("ix_integrante_pokemon_id", "integranteequipobase", ["pokemon_id"])

def downgrade():
    op.drop_index("ix_integrante_pokemon_id", table_name="integranteequipobase")
    op.drop_index("ix_integrante_equipo_id", table_name="integranteequipobase")
    op.drop_table("integranteequipobase")
