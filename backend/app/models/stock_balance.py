"""
Created at: Oct 24, 2026
Purpose: Defines the StockBalance model to track product quantities at each location and prevent duplicate or negative stock balances.
"""

from sqlalchemy import CheckConstraint, ForeignKey, Integer, UniqueConstraint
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
        ForeignKey("products.id"),
        nullable=False,
    ) # References the product whose quantity is being tracked

    location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id"),
        nullable=False,
    ) # References the location where the product is stored 

    quantity: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    ) # Stores the available quantity of the product at this location
