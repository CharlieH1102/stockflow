"""Add Product SKU and reorder level

Revision ID: f460f1fccebe
Revises: a442450074dd
Create Date: 2026-12-16 19:00:08.940218

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f460f1fccebe'
down_revision: Union[str, Sequence[str], None] = 'a442450074dd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "products",
        sa.Column("sku", sa.String(50), nullable=True)
    )

    op.execute(
        "UPDATE products SET sku = 'SKU-' || id::text"
    )

    op.alter_column("products", "sku", nullable=False)

    op.create_unique_constraint(
        "uq_products_sku", "products", ["sku"]
    )

    op.add_column(
        "products",
        sa.Column(
            "reorder_level",
            sa.Integer(),
            nullable=False,
            server_default="10"
        )
    )

    op.create_check_constraint(
        "check_reorder_level",
        "products",
        "reorder_level >= 0"
    )


def downgrade() -> None:
    op.drop_constraint(
        "check_reorder_level", "products", type_="check"
    )

    op.drop_constraint(
        "uq_products_sku", "products", type_="unique"
    )

    op.drop_column("products", "reorder_level")
    op.drop_column("products", "sku")
