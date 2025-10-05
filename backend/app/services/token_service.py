"""Token service for managing encrypted OAuth tokens."""

from datetime import datetime
from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models import OAuthToken, EncryptionKey
from app.schemas.token import TokenData, TokenDecrypted
from app.services.encryption_service import get_encryption_service


class TokenService:
    """Service for storing, retrieving, and refreshing OAuth tokens."""
    
    def __init__(self, db: Session):
        """
        Initialize token service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.encryption_service = get_encryption_service()
    
    async def store_token(
        self,
        user_id: UUID,
        token_data: TokenData
    ) -> OAuthToken:
        """
        Store encrypted OAuth token for a user.
        
        Args:
            user_id: User ID
            token_data: Token data to store
            
        Returns:
            Created OAuthToken instance
        """
        # Get user's encryption key
        encryption_key = self.db.query(EncryptionKey).filter(
            EncryptionKey.user_id == user_id
        ).first()
        
        if not encryption_key:
            raise ValueError(f"Encryption key not found for user {user_id}")
        
        # Encrypt tokens
        access_token_encrypted = self.encryption_service.encrypt_token(
            token_data.access_token,
            encryption_key.key_encrypted,
            encryption_key.salt
        )
        
        refresh_token_encrypted = None
        if token_data.refresh_token:
            refresh_token_encrypted = self.encryption_service.encrypt_token(
                token_data.refresh_token,
                encryption_key.key_encrypted,
                encryption_key.salt
            )
        
        # Check if token already exists for this provider
        existing_token = self.db.query(OAuthToken).filter(
            and_(
                OAuthToken.user_id == user_id,
                OAuthToken.provider == token_data.provider,
                OAuthToken.xero_tenant_id == token_data.xero_tenant_id
            )
        ).first()
        
        if existing_token:
            # Update existing token
            existing_token.access_token_encrypted = access_token_encrypted
            existing_token.refresh_token_encrypted = refresh_token_encrypted
            existing_token.token_type = token_data.token_type
            existing_token.expires_at = token_data.expires_at
            existing_token.scope = token_data.scope
            existing_token.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(existing_token)
            return existing_token
        else:
            # Create new token
            oauth_token = OAuthToken(
                user_id=user_id,
                provider=token_data.provider,
                access_token_encrypted=access_token_encrypted,
                refresh_token_encrypted=refresh_token_encrypted,
                token_type=token_data.token_type,
                expires_at=token_data.expires_at,
                scope=token_data.scope,
                xero_tenant_id=token_data.xero_tenant_id
            )
            self.db.add(oauth_token)
            self.db.commit()
            self.db.refresh(oauth_token)
            return oauth_token
    
    async def retrieve_token(
        self,
        user_id: UUID,
        provider: str,
        xero_tenant_id: Optional[str] = None
    ) -> Optional[TokenDecrypted]:
        """
        Retrieve and decrypt OAuth token for a user.
        
        Args:
            user_id: User ID
            provider: OAuth provider ('google' or 'xero')
            xero_tenant_id: Optional Xero tenant ID
            
        Returns:
            Decrypted token data or None if not found
        """
        # Get token from database
        query = self.db.query(OAuthToken).filter(
            and_(
                OAuthToken.user_id == user_id,
                OAuthToken.provider == provider
            )
        )
        
        if xero_tenant_id:
            query = query.filter(OAuthToken.xero_tenant_id == xero_tenant_id)
        
        oauth_token = query.first()
        
        if not oauth_token:
            return None
        
        # Get user's encryption key
        encryption_key = self.db.query(EncryptionKey).filter(
            EncryptionKey.user_id == user_id
        ).first()
        
        if not encryption_key:
            raise ValueError(f"Encryption key not found for user {user_id}")
        
        # Decrypt tokens
        access_token = self.encryption_service.decrypt_token(
            oauth_token.access_token_encrypted,
            encryption_key.key_encrypted,
            encryption_key.salt
        )
        
        refresh_token = None
        if oauth_token.refresh_token_encrypted:
            refresh_token = self.encryption_service.decrypt_token(
                oauth_token.refresh_token_encrypted,
                encryption_key.key_encrypted,
                encryption_key.salt
            )
        
        return TokenDecrypted(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type=oauth_token.token_type or "Bearer",
            expires_at=oauth_token.expires_at,
            scope=oauth_token.scope,
            xero_tenant_id=oauth_token.xero_tenant_id
        )
    
    async def delete_token(
        self,
        user_id: UUID,
        provider: str,
        xero_tenant_id: Optional[str] = None
    ) -> bool:
        """
        Delete OAuth token for a user.
        
        Args:
            user_id: User ID
            provider: OAuth provider
            xero_tenant_id: Optional Xero tenant ID
            
        Returns:
            True if token was deleted, False if not found
        """
        query = self.db.query(OAuthToken).filter(
            and_(
                OAuthToken.user_id == user_id,
                OAuthToken.provider == provider
            )
        )
        
        if xero_tenant_id:
            query = query.filter(OAuthToken.xero_tenant_id == xero_tenant_id)
        
        oauth_token = query.first()
        
        if oauth_token:
            self.db.delete(oauth_token)
            self.db.commit()
            return True
        
        return False
    
    async def list_user_tokens(self, user_id: UUID) -> List[OAuthToken]:
        """
        List all OAuth tokens for a user (without decrypting).
        
        Args:
            user_id: User ID
            
        Returns:
            List of OAuthToken instances
        """
        return self.db.query(OAuthToken).filter(
            OAuthToken.user_id == user_id
        ).all()
    
    async def is_token_expired(self, user_id: UUID, provider: str) -> bool:
        """
        Check if a token is expired.
        
        Args:
            user_id: User ID
            provider: OAuth provider
            
        Returns:
            True if expired or not found, False otherwise
        """
        oauth_token = self.db.query(OAuthToken).filter(
            and_(
                OAuthToken.user_id == user_id,
                OAuthToken.provider == provider
            )
        ).first()
        
        if not oauth_token or not oauth_token.expires_at:
            return True
        
        return oauth_token.expires_at < datetime.utcnow()


def get_token_service(db: Session) -> TokenService:
    """
    Factory function to create TokenService instance.
    
    Args:
        db: Database session
        
    Returns:
        TokenService instance
    """
    return TokenService(db)
