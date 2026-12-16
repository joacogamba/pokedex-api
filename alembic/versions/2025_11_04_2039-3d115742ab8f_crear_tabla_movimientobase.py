"""crear tabla movimientobase

Revision ID: 3d115742ab8f
Revises: a77be7a2d50e
Create Date: 2025-11-04 20:39:56.471325

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3d115742ab8f'
down_revision: Union[str, Sequence[str], None] = 'a77be7a2d50e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "movimientobase",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("tipo_id", sa.Integer(), nullable=False),
        sa.Column("categoria", sa.Text(), nullable=False),
        sa.Column("potencia", sa.Integer(), nullable=False),
        sa.Column("precision", sa.Integer(), nullable=False),
        sa.Column("pp", sa.Integer(), nullable=False),
        sa.Column("efecto", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["tipo_id"], ["tipobase.id"]),
    )
    op.create_index("ix_movimientobase_tipo_id", "movimientobase", ["tipo_id"])

def downgrade():
    op.drop_index("ix_movimientobase_tipo_id", table_name="movimientobase")
    op.drop_table("movimientobase")
