"""User schemas for request/response validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, UUID4


class UserBase(BaseModel):
    """Base user schema with common fields."""
    email: EmailStr
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a new user."""
    google_id: str = Field(..., min_length=1)
    gdpr_consent_at: Optional[datetime] = None


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: Optional[bool] = None
    gdpr_consent_at: Optional[datetime] = None


class UserResponse(UserBase):
    """Schema for user response data."""
    id: UUID4
    google_id: str
    created_at: datetime
    updated_at: datetime
    last_login_at: Optional[datetime] = None
    is_active: bool
    gdpr_consent_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True  # Pydantic V2 (was orm_mode in V1)


class UserPublic(BaseModel):
    """Public user information (minimal data exposure)."""
    id: UUID4
    email: EmailStr
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    
    class Config:
        from_attributes = True
