"""Token schemas for OAuth token management."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, UUID4, Field


class TokenBase(BaseModel):
    """Base token schema."""
    provider: str = Field(..., description="OAuth provider name ('google' or 'xero')")
    token_type: Optional[str] = "Bearer"
    scope: Optional[List[str]] = None


class TokenData(TokenBase):
    """Token data from OAuth provider (before encryption)."""
    access_token: str
    refresh_token: Optional[str] = None
    expires_at: Optional[datetime] = None
    xero_tenant_id: Optional[str] = None


class TokenCreate(TokenBase):
    """Schema for creating encrypted token in database."""
    user_id: UUID4
    access_token_encrypted: bytes
    refresh_token_encrypted: Optional[bytes] = None
    expires_at: Optional[datetime] = None
    xero_tenant_id: Optional[str] = None


class TokenResponse(BaseModel):
    """Schema for token response (without sensitive data)."""
    id: UUID4
    provider: str
    token_type: Optional[str]
    expires_at: Optional[datetime]
    scope: Optional[List[str]]
    xero_tenant_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TokenRefresh(BaseModel):
    """Schema for token refresh request."""
    provider: str
    xero_tenant_id: Optional[str] = None


class TokenDecrypted(BaseModel):
    """Decrypted token data for internal use."""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str
    expires_at: Optional[datetime] = None
    scope: Optional[List[str]] = None
    xero_tenant_id: Optional[str] = None
