"""
Last edited at: Oct 31, 2026

Purpose: Defines Pydantic schemas for validating authentication
requests and formatting authenticated user information.
"""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Defines the information required when creating a staff account.
class UserCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(min_length=1, max_length=30)


# Defines the information required when logging in.
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Defines the safe user information returned by the API.
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
