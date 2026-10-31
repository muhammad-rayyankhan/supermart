"""
Last edited at: Oct 31, 2026

Purpose: Defines Pydantic schemas for validating replenishment
requests and formatting request information returned by the API.
"""

from pydantic import BaseModel, ConfigDict, Field


# Defines the information required to create a replenishment request.
class ReplenishmentRequestCreate(BaseModel):
    product_id: int = Field(gt=0)
    source_location_id: int = Field(gt=0)
    destination_location_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    notes: str | None = None


# Defines the information a supervisor can provide when reviewing a request.
class ReplenishmentRequestReview(BaseModel):
    notes: str | None = None


# Defines the replenishment request information returned by the API.
class ReplenishmentRequestResponse(BaseModel):
    id: int
    product_id: int
    source_location_id: int
    destination_location_id: int
    quantity: int
    requested_by: int
    reviewed_by: int | None
    status: str
    notes: str | None

    model_config = ConfigDict(from_attributes=True)
