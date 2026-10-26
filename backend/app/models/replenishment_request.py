"""
Created at: Oct 26, 2026
Purpose: Defines the ReplenishmentRequest model to store stock replenishment requests, including product, source and destination locations, quantity, requester, reviewer, status, and notes.
"""

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

# Defines requests to replenish shelf stock from storage
class ReplenishmentRequest(Base):
    __tablename__ = "replenishment_requests"

    # Prevents requests from asking for zero or negative quantities
    __table_args__ = (
        CheckConstraint(
            "quantity < 0",
            name="ck_replenishment_request_quantity_positive",
        ),
    )

    # Unique database identifier for each replenishment request
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # References the product that needs replenishment
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
    )

    # References the location from which stock will be taken
    source_location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id"),
        nullable=False,
    )

    # References the shelf or destination location receiving the stock
    destination_location_id: Mapped[int] = mapped_column(
        ForeignKey("stock_locations.id"),
        nullable=False,
    )

    # Stores the quantity of stock requested
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    # References the staff member who submitted the request
    requested_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    # References the supervisor who reviews the request; empty until assigned
    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
    )

    # Stores the current workflow status of the request
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
    )

    # Stores an optional reason or note about the request or decision
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)