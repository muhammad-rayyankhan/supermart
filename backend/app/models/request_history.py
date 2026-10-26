"""
Created at: Oct 26, 2026
Purpose: Defines the RequestHistory model to maintain an audit trail of replenishment request status changes, recording who performed each action, previous and new statuses, comments, and timestamps.
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

# Records status changes and actions performed on replenishment requests
class RequestHistory(Base):
    __tablename__ = "request_history"

    # Unique database identifier for each history entry
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # References the replenishment request associated with this event
    request_id: Mapped[int] = mapped_column(
        ForeignKey("replenishment_requests.id"),
        nullable=False,
        index=True,
    )

    # References the user who performed the action
    changed_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    # Stores the status before the action, if one existed
    previous_status: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    # Stores the status after the action
    new_status: Mapped[str] = mapped_column(String(20), nullable=False)

    # Stores an optional explanation for the status change
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Records when the history entry was created
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
