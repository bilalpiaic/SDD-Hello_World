"""Session service for managing user sessions."""

import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from app.models import Session as SessionModel, User
from app.config import get_settings


class SessionService:
    """Service for creating, validating, and managing user sessions."""
    
    def __init__(self, db: Session):
        """
        Initialize session service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.settings = get_settings()
    
    def create_session(
        self,
        user_id: UUID,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new session for a user.
        
        Args:
            user_id: User ID
            ip_address: Client IP address
            user_agent: Client user agent string
            
        Returns:
            Dict with session_token (JWT) and csrf_token
        """
        # Generate CSRF token
        csrf_token = secrets.token_urlsafe(32)
        
        # Create JWT payload
        expires_at = datetime.utcnow() + timedelta(seconds=self.settings.SESSION_EXPIRY_SECONDS)
        payload = {
            "sub": str(user_id),
            "exp": expires_at,
            "iat": datetime.utcnow(),
            "csrf": csrf_token
        }
        
        # Generate JWT token
        jwt_token = jwt.encode(
            payload,
            self.settings.JWT_SECRET_KEY,
            algorithm=self.settings.JWT_ALGORITHM
        )
        
        # Hash the JWT token for storage
        token_hash = hashlib.sha256(jwt_token.encode()).hexdigest()
        
        # Create session in database
        session = SessionModel(
            user_id=user_id,
            token=token_hash,
            csrf_token=csrf_token,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        return {
            "session_token": jwt_token,
            "csrf_token": csrf_token,
            "expires_at": expires_at
        }
    
    def validate_session(self, session_token: str) -> Optional[Dict[str, Any]]:
        """
        Validate a session token and return session data.
        
        Args:
            session_token: JWT session token
            
        Returns:
            Dict with user_id and session info, or None if invalid
        """
        try:
            # Decode JWT
            payload = jwt.decode(
                session_token,
                self.settings.JWT_SECRET_KEY,
                algorithms=[self.settings.JWT_ALGORITHM]
            )
            
            user_id = UUID(payload.get("sub"))
            csrf_token = payload.get("csrf")
            
            # Hash token for lookup
            token_hash = hashlib.sha256(session_token.encode()).hexdigest()
            
            # Check if session exists in database
            session = self.db.query(SessionModel).filter(
                SessionModel.token == token_hash,
                SessionModel.user_id == user_id
            ).first()
            
            if not session:
                return None
            
            # Check if session is expired
            if session.expires_at < datetime.utcnow():
                # Delete expired session
                self.db.delete(session)
                self.db.commit()
                return None
            
            # Update last activity
            session.last_activity_at = datetime.utcnow()
            self.db.commit()
            
            return {
                "user_id": user_id,
                "session_id": session.id,
                "csrf_token": csrf_token,
                "expires_at": session.expires_at
            }
            
        except (JWTError, ValueError, KeyError):
            return None
    
    def extend_session(self, session_token: str) -> Optional[Dict[str, Any]]:
        """
        Extend a session's expiration time.
        
        Args:
            session_token: JWT session token
            
        Returns:
            New session data with updated token, or None if invalid
        """
        # Validate current session
        session_data = self.validate_session(session_token)
        
        if not session_data:
            return None
        
        # Revoke old session
        self.revoke_session(session_token)
        
        # Create new session
        return self.create_session(session_data["user_id"])
    
    def revoke_session(self, session_token: str) -> bool:
        """
        Revoke a session (logout).
        
        Args:
            session_token: JWT session token
            
        Returns:
            True if session was revoked, False if not found
        """
        try:
            # Hash token for lookup
            token_hash = hashlib.sha256(session_token.encode()).hexdigest()
            
            # Find and delete session
            session = self.db.query(SessionModel).filter(
                SessionModel.token == token_hash
            ).first()
            
            if session:
                self.db.delete(session)
                self.db.commit()
                return True
            
            return False
            
        except Exception:
            return False
    
    def revoke_all_user_sessions(self, user_id: UUID) -> int:
        """
        Revoke all sessions for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Number of sessions revoked
        """
        sessions = self.db.query(SessionModel).filter(
            SessionModel.user_id == user_id
        ).all()
        
        count = len(sessions)
        
        for session in sessions:
            self.db.delete(session)
        
        self.db.commit()
        return count
    
    def cleanup_expired_sessions(self) -> int:
        """
        Remove all expired sessions from database.
        
        Returns:
            Number of sessions removed
        """
        expired_sessions = self.db.query(SessionModel).filter(
            SessionModel.expires_at < datetime.utcnow()
        ).all()
        
        count = len(expired_sessions)
        
        for session in expired_sessions:
            self.db.delete(session)
        
        self.db.commit()
        return count
    
    def get_user_sessions(self, user_id: UUID) -> list:
        """
        Get all active sessions for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of active SessionModel instances
        """
        return self.db.query(SessionModel).filter(
            SessionModel.user_id == user_id,
            SessionModel.expires_at > datetime.utcnow()
        ).all()
    
    def verify_csrf_token(self, session_token: str, csrf_token: str) -> bool:
        """
        Verify CSRF token matches session.
        
        Args:
            session_token: JWT session token
            csrf_token: CSRF token to verify
            
        Returns:
            True if valid, False otherwise
        """
        session_data = self.validate_session(session_token)
        
        if not session_data:
            return False
        
        return session_data.get("csrf_token") == csrf_token


def get_session_service(db: Session) -> SessionService:
    """
    Factory function to create SessionService instance.
    
    Args:
        db: Database session
        
    Returns:
        SessionService instance
    """
    return SessionService(db)
