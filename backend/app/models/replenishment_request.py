"""
Created at: Oct 26, 2026
Purpose: Defines the ReplenishmentRequest model to store stock replenishment requests, including product, source and destination locations, quantity, requester, reviewer, status, and notes.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

# Defines requests to replenish shelf stock from storage
class ReplenishmentRequest(Base):
    __tablename__ = "replenishment_requests"

    # Prevents requests from asking for zero or negative quantities or same-location transfers
    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="ck_replenishment_request_quantity_positive",
        ),
        CheckConstraint(
            "source_location_id <> destination_location_id",
            name="ck_replenishment_request_distinct_locations",
        ),
    )

    # Unique database identifier for each replenishment request
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # References the product that needs replenishment
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    # References the location from which stock will be taken
    source_location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # References the shelf or destination location receiving the stock
    destination_location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # Stores the quantity of stock requested in the product's canonical unit
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)

    # References the staff member who submitted the request
    requested_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # References the supervisor who reviews the request; empty until assigned
    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    # Stores the current workflow status of the request
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        index=True,
        nullable=False,
    )

    # Stores an optional reason or note about the request or decision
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