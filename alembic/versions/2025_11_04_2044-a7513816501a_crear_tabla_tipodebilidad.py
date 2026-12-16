"""crear tabla tipodebilidad

Revision ID: a7513816501a
Revises: ce80487a2e36
Create Date: 2025-11-04 20:44:51.306590

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a7513816501a'
down_revision: Union[str, Sequence[str], None] = 'ce80487a2e36'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        "tipodebilidad",
        sa.Column("tipo_id", sa.Integer(), nullable=False),
        sa.Column("debil_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("tipo_id", "debil_id"),
        sa.ForeignKeyConstraint(["tipo_id"], ["tipobase.id"]),
        sa.ForeignKeyConstraint(["debil_id"], ["tipobase.id"]),
    )
    op.create_index("ix_tipodebilidad_debil_id", "tipodebilidad", ["debil_id"])

def downgrade():
    op.drop_index("ix_tipodebilidad_debil_id", table_name="tipodebilidad")
    op.drop_table("tipodebilidad")
