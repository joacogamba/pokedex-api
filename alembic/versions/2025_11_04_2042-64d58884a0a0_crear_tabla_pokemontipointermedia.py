"""crear tabla pokemontipointermedia

Revision ID: 64d58884a0a0
Revises: 7882283e51d9
Create Date: 2025-11-04 20:42:49.157271

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '64d58884a0a0'
down_revision: Union[str, Sequence[str], None] = '7882283e51d9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "pokemontipointermedia",
        sa.Column("pokemon_id", sa.Integer(), nullable=False),
        sa.Column("tipo_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("pokemon_id", "tipo_id"),
        sa.ForeignKeyConstraint(["pokemon_id"], ["listarpokemonbase.id"]),
        sa.ForeignKeyConstraint(["tipo_id"], ["tipobase.id"]),
    )
    op.create_index("ix_pokemontipo_tipo_id", "pokemontipointermedia", ["tipo_id"])

def downgrade():
    op.drop_index("ix_pokemontipo_tipo_id", table_name="pokemontipointermedia")
    op.drop_table("pokemontipointermedia")
