"""OAuth token model for storing encrypted OAuth credentials."""

from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, LargeBinary, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class OAuthToken(Base):
    """OAuth token model for storing encrypted access and refresh tokens."""
    
    __tablename__ = "oauth_tokens"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign key to user
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # OAuth provider
    provider = Column(String(50), nullable=False)  # 'google' or 'xero'
    
    # Encrypted tokens (AES-256-GCM encrypted)
    access_token_encrypted = Column(LargeBinary, nullable=False)
    refresh_token_encrypted = Column(LargeBinary)
    
    # Token metadata
    token_type = Column(String(50))
    expires_at = Column(DateTime(timezone=True), index=True)
    scope = Column(ARRAY(String))  # Array of granted scopes
    
    # Xero-specific fields
    xero_tenant_id = Column(String(255))  # For Xero multi-org support
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="oauth_tokens")
    
    def __repr__(self):
        return f"<OAuthToken(id={self.id}, provider={self.provider}, user_id={self.user_id})>"
