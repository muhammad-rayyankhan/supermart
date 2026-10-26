"""
Created at: Oct 24, 2026
Purpose: Defines the Product model to store product details, including SKU (stock keeping unit used to identify each product), name, description, and active status
"""

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True) # Unique database identifier for each product

    sku: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    ) # Unique stock-keeping unit (SKU) used to identify a product

    name: Mapped[str] = mapped_column(String(150), nullable=False) # Stores the product's display name

    description: Mapped[str | None] = mapped_column(String(500), nullable=True) # Stores an optional description of the product

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    ) # Indicates whether the product is available for use in the system