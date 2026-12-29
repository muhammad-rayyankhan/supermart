"""
Created at: Oct 24, 2026
Purpose: Defines the StockBalance model to track product quantities at each location and prevent duplicate or negative stock balances.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class StockBalance(Base):
    __tablename__ = "stock_balances"

    # Ensures each product has only one balance record per location
    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "location_id",
            name="uq_stock_balance_product_location",
        ),

        # Prevent stock quantities from becoming negative
        CheckConstraint(
            "quantity >= 0",
            name="ck_stock_balance_quantity_nonnegative",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True) # Unique database identifier for each stock balance record

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    ) # References the product whose quantity is being tracked

    location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    ) # References the location where the product is stored 

    # Stored in the product's canonical unit_of_measure (e.g., pcs, kg, litre)
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        default=Decimal("0.000"),
        server_default="0.000",
        nullable=False,
    ) # Stores the available quantity of the product at this location

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
