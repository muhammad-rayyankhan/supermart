"""
Purpose: Defines the append-only InventoryTransaction ledger model recording
every physical stock movement with sign conventions, transfer grouping, and
sales traceability.
"""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"

    __table_args__ = (
        CheckConstraint(
            "transaction_type IN ('receipt', 'sale', 'adjustment', "
            "'damaged', 'expired', 'transfer_in', 'transfer_out')",
            name="ck_inv_tx_valid_type",
        ),
        CheckConstraint("quantity_delta <> 0", name="ck_inv_tx_delta_nonzero"),
        CheckConstraint("quantity_before >= 0", name="ck_inv_tx_before_nonnegative"),
        CheckConstraint("quantity_after >= 0", name="ck_inv_tx_after_nonnegative"),
        CheckConstraint(
            "quantity_after = quantity_before + quantity_delta",
            name="ck_inv_tx_balance_math",
        ),
        CheckConstraint(
            "unit_cost IS NULL OR unit_cost >= 0",
            name="ck_inv_tx_unit_cost_nonnegative",
        ),
        # Enforce strict sign conventions by transaction type.
        CheckConstraint(
            "(transaction_type IN ('receipt', 'transfer_in') AND quantity_delta > 0) "
            "OR (transaction_type IN ('sale', 'transfer_out', 'damaged', 'expired') AND quantity_delta < 0) "
            "OR (transaction_type = 'adjustment' AND quantity_delta <> 0)",
            name="ck_inv_tx_sign_convention",
        ),
        # Require transfer_group_id for transfers and forbid it on non-transfers.
        CheckConstraint(
            "(transaction_type IN ('transfer_in', 'transfer_out') AND transfer_group_id IS NOT NULL) "
            "OR (transaction_type NOT IN ('transfer_in', 'transfer_out') AND transfer_group_id IS NULL)",
            name="ck_inv_tx_transfer_group_rule",
        ),
        # Ensure sales_record_id is only attached to negative 'sale' movements.
        CheckConstraint(
            "sales_record_id IS NULL OR (transaction_type = 'sale' AND quantity_delta < 0)",
            name="ck_inv_tx_sales_link_rule",
        ),
        # Ensure each sales_record produces at most one inventory movement.
        Index(
            "uq_inv_tx_sales_record",
            "sales_record_id",
            unique=True,
            postgresql_where=text("sales_record_id IS NOT NULL"),
        ),
        Index("ix_inv_tx_product_created_at", "product_id", "created_at"),
        Index("ix_inv_tx_location_created_at", "location_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )

    location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id", ondelete="RESTRICT"),
        nullable=False,
    )

    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)

    # Stored in the product's canonical unit_of_measure.
    quantity_delta: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)

    quantity_before: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)

    quantity_after: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)

    unit_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)

    # Links the transfer_out and transfer_in rows of an internal transfer.
    transfer_group_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        index=True,
        nullable=True,
    )

    # Direct FK to sales_records for 1-to-1 sale-to-stock-deduction traceability.
    # Indexed for non-null values by uq_inv_tx_sales_record.
    sales_record_id: Mapped[int | None] = mapped_column(
        ForeignKey("sales_records.id", ondelete="RESTRICT"),
        nullable=True,
    )

    # Supplementary polymorphic reference (e.g., goods_receipt, replenishment_request).
    reference_type: Mapped[str | None] = mapped_column(String(40), nullable=True)

    reference_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    performed_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
