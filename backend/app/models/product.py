"""
Created at: Oct 24, 2026
Purpose: Defines the Product model to store product details, including SKU (stock keeping unit used to identify each product), name, description, and active status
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
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        Index(
            "uq_products_barcode",
            "barcode",
            unique=True,
            postgresql_where=text("barcode IS NOT NULL"),
        ),
        CheckConstraint("purchase_price >= 0", name="ck_products_purchase_price_nonnegative"),
        CheckConstraint("selling_price >= 0", name="ck_products_selling_price_nonnegative"),
        CheckConstraint("min_stock_level >= 0", name="ck_products_min_stock_nonnegative"),
        CheckConstraint("reorder_level >= 0", name="ck_products_reorder_level_nonnegative"),
        CheckConstraint("safety_stock >= 0", name="ck_products_safety_stock_nonnegative"),
        CheckConstraint("lead_time_days >= 0", name="ck_products_lead_time_nonnegative"),
        CheckConstraint(
            "max_stock_level IS NULL OR max_stock_level >= min_stock_level",
            name="ck_products_max_ge_min",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True) # Unique database identifier for each product

    sku: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    ) # Unique stock-keeping unit (SKU) used to identify a product

    barcode: Mapped[str | None] = mapped_column(String(64), nullable=True)

    name: Mapped[str] = mapped_column(String(150), nullable=False) # Stores the product's display name

    description: Mapped[str | None] = mapped_column(String(500), nullable=True) # Stores an optional description of the product

    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT"),
        index=True,
        nullable=True,
    )

    brand: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Canonical unit of measure for all stock, sales, and PO quantities of this product
    unit_of_measure: Mapped[str] = mapped_column(
        String(30),
        default="pcs",
        server_default="pcs",
        nullable=False,
    )

    # General/default purchase cost (distinct from supplier_products.unit_cost and PO item cost)
    purchase_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        server_default="0.00",
        nullable=False,
    )

    selling_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        server_default="0.00",
        nullable=False,
    )

    min_stock_level: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        default=Decimal("0.000"),
        server_default="0.000",
        nullable=False,
    )

    max_stock_level: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 3),
        nullable=True,
    )

    reorder_level: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        default=Decimal("0.000"),
        server_default="0.000",
        nullable=False,
    )

    safety_stock: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        default=Decimal("0.000"),
        server_default="0.000",
        nullable=False,
    )

    lead_time_days: Mapped[int] = mapped_column(
        Integer,
        default=1,
        server_default="1",
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    ) # Indicates whether the product is available for use in the system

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