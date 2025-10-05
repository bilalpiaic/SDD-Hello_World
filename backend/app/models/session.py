"""Session model for managing user sessions."""

from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class Session(Base):
    """Session model for managing JWT-based user sessions."""
    
    __tablename__ = "sessions"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign key to user
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # JWT token hash (for validation and revocation)
    token = Column(String(255), unique=True, nullable=False, index=True)
    
    # CSRF protection token
    csrf_token = Column(String(255), unique=True, nullable=False)
    
    # Session metadata
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
    last_activity_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Client information (for security tracking)
    ip_address = Column(INET)
    user_agent = Column(String)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    
    def __repr__(self):
        return f"<Session(id={self.id}, user_id={self.user_id}, expires_at={self.expires_at})>"
