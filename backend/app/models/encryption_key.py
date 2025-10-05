"""Encryption key model for per-user encryption keys."""

from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, LargeBinary
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class EncryptionKey(Base):
    """Per-user encryption key for token encryption."""
    
    __tablename__ = "encryption_keys"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign key to user (one-to-one relationship)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Encrypted master key (encrypted with application master key)
    key_encrypted = Column(LargeBinary, nullable=False)
    
    # Salt for key derivation
    salt = Column(LargeBinary, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    rotated_at = Column(DateTime(timezone=True))  # For key rotation tracking
    
    # Relationships
    user = relationship("User", back_populates="encryption_key")
    
    def __repr__(self):
        return f"<EncryptionKey(id={self.id}, user_id={self.user_id})>"
