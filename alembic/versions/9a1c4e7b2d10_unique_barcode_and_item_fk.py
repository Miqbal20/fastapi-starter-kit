"""unique product barcode and transaction item foreign key

Fails if existing data has duplicate barcodes or orphaned items; clean those up first.

Revision ID: 9a1c4e7b2d10
Revises: f128ad3633be
Create Date: 2026-12-27
"""

from collections.abc import Sequence

from alembic import op

revision: str = "9a1c4e7b2d10"
down_revision: str | Sequence[str] | None = "f128ad3633be"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

FK_NAME = "fk_transaction_item_transaction_id_transaction"


def upgrade() -> None:
    op.drop_index("ix_product_barcode", table_name="product")
    op.create_index("ix_product_barcode", "product", ["barcode"], unique=True)
    with op.batch_alter_table("transaction_item") as batch:
        batch.create_foreign_key(FK_NAME, "transaction", ["transaction_id"], ["id"])


def downgrade() -> None:
    with op.batch_alter_table("transaction_item") as batch:
        batch.drop_constraint(FK_NAME, type_="foreignkey")
    op.drop_index("ix_product_barcode", table_name="product")
    op.create_index("ix_product_barcode", "product", ["barcode"], unique=False)
