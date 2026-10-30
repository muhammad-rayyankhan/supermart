"""
Last edited: Oct 30, 2026
Purpose: Defines Pydantic schemas for validating incoming product data and formatting product information returned by the API.
"""

from pydantic import BaseModel, ConfigDict, Field

# Defines the fields required when creating a project
class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=500)

# Defines the fields that can be updated for an existing project
class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None

# Defines the product information returned by the API
class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    description: str | None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)