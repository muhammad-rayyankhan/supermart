"""
Purpose: Defines the SalesRecord model to capture product sales over time for
Average Daily Sales (ADS), trend analysis, and fast/slow-moving reporting.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class SalesRecord(Base):
    __tablename__ = "sales_records"

    __table_args__ = (
        CheckConstraint("quantity_sold > 0", name="ck_sales_records_qty_positive"),
        CheckConstraint("unit_price >= 0", name="ck_sales_records_unit_price_nonnegative"),
        Index("ix_sales_records_product_sold_at", "product_id", "sold_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )

    location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    # Stored in the product's canonical unit_of_measure.
    quantity_sold: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)

    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    sold_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
        nullable=False,
    )

    recorded_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
