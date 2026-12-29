"""
Created at: Oct 24, 2026
Purpose: Defines the StockLocation model to represent locations where products are stored, such as the stockroom and shop floor.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class StockLocation(Base):
    __tablename__ = "stock_locations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True) # Unique database identifier for each stock location

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    ) # Stores the location name, such as Storage Room or Shop Floor

    location_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    ) # Identifies the type of location, such as storage or shelf

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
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