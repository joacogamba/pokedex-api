"""crear tabla movimientointegrante

Revision ID: 654d525eeccc
Revises: ce320cfa6ae6
Create Date: 2025-11-04 20:53:23.646154

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '654d525eeccc'
down_revision: Union[str, Sequence[str], None] = 'ce320cfa6ae6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "movimientointegrante",
        sa.Column("integrante_id", sa.Integer(), nullable=False),
        sa.Column("movimiento_id", sa.Integer(), nullable=False),

        sa.ForeignKeyConstraint(["integrante_id"], ["integranteequipobase.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["movimiento_id"], ["movimientobase.id"]),
        sa.PrimaryKeyConstraint("integrante_id", "movimiento_id"),
    )
    op.create_index("ix_movint_integrante", "movimientointegrante", ["integrante_id"])
    op.create_index("ix_movint_movimiento", "movimientointegrante", ["movimiento_id"])

def downgrade():
    op.drop_index("ix_movint_movimiento", table_name="movimientointegrante")
    op.drop_index("ix_movint_integrante", table_name="movimientointegrante")
    op.drop_table("movimientointegrante")
