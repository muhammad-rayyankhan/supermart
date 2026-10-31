"""
Last edited: Oct 30, 2026
Purpose: Defines Pydantic schemas for validating stock location data and formatting stock location information returned by the API
"""

from pydantic import BaseModel, ConfigDict, Field

# Defines the fields required when creating a stock location
class StockLocationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    location_type: str = Field(min_length=1, max_length=30)

# Defines the fields that can be updated for an existing stock location
class StockLocationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    location_type: str | None = Field(default=None, min_length=1, max_length=30)

# Defines the stock location information returned by the API
class StockLocationResponse(BaseModel):
    id: int
    name: str
    location_type: str

    model_config = ConfigDict(from_attributes=True)