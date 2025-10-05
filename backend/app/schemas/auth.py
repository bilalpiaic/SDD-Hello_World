"""Auth schemas for authentication and authorization."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, UUID4


class SessionInfo(BaseModel):
    """Schema for current session information."""
    user: "UserSessionInfo"
    xero_connected: bool
    expires_at: datetime
    
    class Config:
        from_attributes = True


class UserSessionInfo(BaseModel):
    """User information within session context."""
    id: UUID4
    email: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    
    class Config:
        from_attributes = True


class XeroTenant(BaseModel):
    """Xero tenant information."""
    tenant_id: str
    tenant_name: str
    tenant_type: str


class XeroConnectionSuccess(BaseModel):
    """Response after successful Xero OAuth connection."""
    connected: bool = True
    tenants: List[XeroTenant]
    message: Optional[str] = "Successfully connected to Xero"


class OAuthState(BaseModel):
    """OAuth state parameter for CSRF protection."""
    state: str
    redirect_uri: str
    provider: str


class LogoutResponse(BaseModel):
    """Response after successful logout."""
    message: str = "Logged out successfully"
    success: bool = True
