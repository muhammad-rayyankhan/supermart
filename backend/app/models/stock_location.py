"""
Created at: Oct 24, 2026
Purpose: Defines the StockLocation model to represent locations where products are stored, such as the stockroom and shop floor.
"""

from sqlalchemy import String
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