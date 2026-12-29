"""
Created at: Oct 13. 2026
Last edited: Oct 24, 2026
Purpose: To create a Database model named "User", which will define the database table that stores staff accounts and their roles
"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True) # Unique ID for each user

    full_name: Mapped[str] = mapped_column(String(150), nullable=False) # Staff member's name

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    ) # Login email

    password_hash: Mapped[str] = mapped_column(String(255), nullable=False) # Stores a password hash, never a plain-text password

    role: Mapped[str] = mapped_column(String(30), nullable=False) # Staff permissions category

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    ) # Whether the account is active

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
