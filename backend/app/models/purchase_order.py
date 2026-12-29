"""
Purpose: Defines PurchaseOrder, PurchaseOrderItem, GoodsReceipt, and
GoodsReceiptItem models for supplier ordering and partial goods receiving.
"""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'pending_approval', 'approved', "
            "'partially_received', 'received', 'cancelled')",
            name="ck_purchase_orders_valid_status",
        ),
        Index("ix_purchase_orders_supplier_status", "supplier_id", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    po_number: Mapped[str] = mapped_column(
        String(40),
        unique=True,
        nullable=False,
    )

    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id", ondelete="RESTRICT"),
        nullable=False,
    )

    destination_location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="draft",
        server_default="draft",
        index=True,
        nullable=False,
    )

    is_auto_generated: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    approved_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    ordered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    expected_delivery_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class PurchaseOrderItem(Base):
    __tablename__ = "purchase_order_items"

    __table_args__ = (
        UniqueConstraint(
            "purchase_order_id",
            "product_id",
            name="uq_po_items_po_product",
        ),
        CheckConstraint("ordered_quantity > 0", name="ck_po_items_ordered_positive"),
        CheckConstraint(
            "received_quantity >= 0 AND received_quantity <= ordered_quantity",
            name="ck_po_items_received_bounds",
        ),
        CheckConstraint("unit_cost >= 0", name="ck_po_items_unit_cost_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id", ondelete="RESTRICT"),
        nullable=False,
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    ordered_quantity: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)

    received_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        default=Decimal("0.000"),
        server_default="0.000",
        nullable=False,
    )

    # Historical cost agreed for this specific purchase order.
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class GoodsReceipt(Base):
    __tablename__ = "goods_receipts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    receipt_number: Mapped[str] = mapped_column(
        String(40),
        unique=True,
        nullable=False,
    )

    received_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class GoodsReceiptItem(Base):
    __tablename__ = "goods_receipt_items"

    __table_args__ = (
        UniqueConstraint(
            "goods_receipt_id",
            "purchase_order_item_id",
            name="uq_goods_receipt_items_receipt_po_item",
        ),
        CheckConstraint(
            "quantity_received > 0",
            name="ck_goods_receipt_items_qty_positive",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    goods_receipt_id: Mapped[int] = mapped_column(
        ForeignKey("goods_receipts.id", ondelete="RESTRICT"),
        nullable=False,
    )

    purchase_order_item_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_order_items.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    quantity_received: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
