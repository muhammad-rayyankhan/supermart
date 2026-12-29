"""
Purpose: Defines Supplier and SupplierProduct models for vendor management,
supplier-specific costs, lead times, and preferred-supplier constraints.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    __table_args__ = (
        CheckConstraint(
            "default_lead_time_days >= 0",
            name="ck_suppliers_lead_time_nonnegative",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    name: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    contact_person: Mapped[str | None] = mapped_column(String(120), nullable=True)

    email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)

    address: Mapped[str | None] = mapped_column(Text, nullable=True)

    default_lead_time_days: Mapped[int] = mapped_column(
        Integer,
        default=3,
        server_default="3",
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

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


class SupplierProduct(Base):
    __tablename__ = "supplier_products"

    __table_args__ = (
        UniqueConstraint(
            "supplier_id",
            "product_id",
            name="uq_supplier_products_supplier_product",
        ),
        # At most one supplier can be marked preferred per product.
        Index(
            "uq_supplier_products_preferred",
            "product_id",
            unique=True,
            postgresql_where=text("is_preferred = true"),
        ),
        CheckConstraint("unit_cost >= 0", name="ck_supplier_products_unit_cost_nonnegative"),
        CheckConstraint("lead_time_days >= 0", name="ck_supplier_products_lead_time_nonnegative"),
        CheckConstraint("min_order_qty > 0", name="ck_supplier_products_min_order_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id", ondelete="RESTRICT"),
        nullable=False,
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    supplier_sku: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Current supplier-specific unit cost (historical PO costs live on purchase_order_items).
    unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    lead_time_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    min_order_qty: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        default=Decimal("1.000"),
        server_default="1.000",
        nullable=False,
    )

    is_preferred: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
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
