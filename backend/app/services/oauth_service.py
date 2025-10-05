"""OAuth service for handling Google and Xero OAuth flows."""

import secrets
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from uuid import UUID
from authlib.integrations.starlette_client import OAuth
from sqlalchemy.orm import Session

from app.models import User, EncryptionKey
from app.schemas.token import TokenData
from app.schemas.auth import XeroTenant
from app.services.encryption_service import get_encryption_service
from app.services.token_service import get_token_service
from app.services.session_service import get_session_service
from app.config import get_settings


class OAuthService:
    """Service for handling OAuth 2.0 flows with Google and Xero."""
    
    def __init__(self, db: Session):
        """
        Initialize OAuth service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.settings = get_settings()
        self.oauth = OAuth()
        self.token_service = get_token_service(db)
        self.session_service = get_session_service(db)
        self.encryption_service = get_encryption_service()
        
        # Register Google OAuth client
        self.oauth.register(
            name='google',
            client_id=self.settings.GOOGLE_CLIENT_ID,
            client_secret=self.settings.GOOGLE_CLIENT_SECRET,
            server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
            client_kwargs={'scope': 'openid email profile'}
        )
        
        # Register Xero OAuth client
        self.oauth.register(
            name='xero',
            client_id=self.settings.XERO_CLIENT_ID,
            client_secret=self.settings.XERO_CLIENT_SECRET,
            authorize_url='https://login.xero.com/identity/connect/authorize',
            authorize_params=None,
            access_token_url='https://identity.xero.com/connect/token',
            access_token_params=None,
            refresh_token_url='https://identity.xero.com/connect/token',
            client_kwargs={'scope': 'openid profile email accounting.transactions offline_access'}
        )
    
    async def initiate_google_oauth(self, redirect_uri: str) -> Dict[str, str]:
        """
        Initiate Google OAuth flow.
        
        Args:
            redirect_uri: Callback URL
            
        Returns:
            Dict with authorization_url and state
        """
        state = secrets.token_urlsafe(32)
        authorization_url = await self.oauth.google.authorize_redirect_url(
            redirect_uri=redirect_uri,
            state=state
        )
        
        return {
            "authorization_url": str(authorization_url),
            "state": state
        }
    
    async def handle_google_callback(
        self,
        code: str,
        state: str,
        redirect_uri: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Handle Google OAuth callback and create/update user.
        
        Args:
            code: Authorization code from Google
            state: State parameter for CSRF protection
            redirect_uri: Callback URL
            ip_address: Client IP address
            user_agent: Client user agent
            
        Returns:
            Dict with session_token, csrf_token, and user info
        """
        # Exchange code for token
        token = await self.oauth.google.authorize_access_token(
            code=code,
            redirect_uri=redirect_uri
        )
        
        # Get user info from Google
        user_info = token.get('userinfo')
        if not user_info:
            raise ValueError("Failed to get user info from Google")
        
        # Find or create user
        user = self.db.query(User).filter(
            User.google_id == user_info['sub']
        ).first()
        
        if user:
            # Update existing user
            user.email = user_info.get('email')
            user.display_name = user_info.get('name')
            user.avatar_url = user_info.get('picture')
            user.last_login_at = datetime.utcnow()
            self.db.commit()
        else:
            # Create new user
            user = User(
                google_id=user_info['sub'],
                email=user_info.get('email'),
                display_name=user_info.get('name'),
                avatar_url=user_info.get('picture'),
                last_login_at=datetime.utcnow(),
                gdpr_consent_at=datetime.utcnow()  # Assuming consent on first login
            )
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            # Create encryption key for new user
            key_encrypted, salt = self.encryption_service.generate_user_key()
            encryption_key = EncryptionKey(
                user_id=user.id,
                key_encrypted=key_encrypted,
                salt=salt
            )
            self.db.add(encryption_key)
            self.db.commit()
        
        # Store Google OAuth token
        token_data = TokenData(
            provider='google',
            access_token=token['access_token'],
            refresh_token=token.get('refresh_token'),
            token_type=token.get('token_type', 'Bearer'),
            expires_at=datetime.utcnow() + timedelta(seconds=token.get('expires_in', 3600)),
            scope=token.get('scope', '').split(' ') if token.get('scope') else None
        )
        await self.token_service.store_token(user.id, token_data)
        
        # Create session
        session_data = self.session_service.create_session(
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        return {
            **session_data,
            "user": {
                "id": str(user.id),
                "email": user.email,
                "display_name": user.display_name,
                "avatar_url": user.avatar_url
            }
        }
    
    async def initiate_xero_oauth(
        self,
        user_id: UUID,
        redirect_uri: str
    ) -> Dict[str, str]:
        """
        Initiate Xero OAuth flow.
        
        Args:
            user_id: Authenticated user ID
            redirect_uri: Callback URL
            
        Returns:
            Dict with authorization_url and state
        """
        # Verify user exists
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        state = secrets.token_urlsafe(32)
        authorization_url = await self.oauth.xero.authorize_redirect_url(
            redirect_uri=redirect_uri,
            state=state
        )
        
        return {
            "authorization_url": str(authorization_url),
            "state": state
        }
    
    async def handle_xero_callback(
        self,
        user_id: UUID,
        code: str,
        state: str,
        redirect_uri: str
    ) -> Dict[str, Any]:
        """
        Handle Xero OAuth callback and store tokens.
        
        Args:
            user_id: Authenticated user ID
            code: Authorization code from Xero
            state: State parameter for CSRF protection
            redirect_uri: Callback URL
            
        Returns:
            Dict with connection status and tenant info
        """
        # Exchange code for token
        token = await self.oauth.xero.authorize_access_token(
            code=code,
            redirect_uri=redirect_uri
        )
        
        # Get Xero tenant connections
        connections_url = "https://api.xero.com/connections"
        async with self.oauth.xero.get(connections_url, token=token) as resp:
            connections = await resp.json()
        
        if not connections:
            raise ValueError("No Xero organizations found")
        
        tenants: List[XeroTenant] = []
        
        # Store token for each tenant
        for connection in connections:
            tenant_id = connection['tenantId']
            
            token_data = TokenData(
                provider='xero',
                access_token=token['access_token'],
                refresh_token=token.get('refresh_token'),
                token_type=token.get('token_type', 'Bearer'),
                expires_at=datetime.utcnow() + timedelta(seconds=token.get('expires_in', 1800)),
                scope=token.get('scope', '').split(' ') if token.get('scope') else None,
                xero_tenant_id=tenant_id
            )
            await self.token_service.store_token(user_id, token_data)
            
            tenants.append(XeroTenant(
                tenant_id=tenant_id,
                tenant_name=connection.get('tenantName', 'Unknown'),
                tenant_type=connection.get('tenantType', 'ORGANISATION')
            ))
        
        return {
            "connected": True,
            "tenants": tenants,
            "message": f"Successfully connected to {len(tenants)} Xero organization(s)"
        }
    
    async def refresh_token(
        self,
        user_id: UUID,
        provider: str,
        xero_tenant_id: Optional[str] = None
    ) -> bool:
        """
        Refresh an OAuth token.
        
        Args:
            user_id: User ID
            provider: OAuth provider ('google' or 'xero')
            xero_tenant_id: Optional Xero tenant ID
            
        Returns:
            True if refresh successful, False otherwise
        """
        # Get current token
        token_decrypted = await self.token_service.retrieve_token(
            user_id, provider, xero_tenant_id
        )
        
        if not token_decrypted or not token_decrypted.refresh_token:
            return False
        
        try:
            # Refresh token with provider
            oauth_client = getattr(self.oauth, provider)
            new_token = await oauth_client.fetch_access_token(
                grant_type='refresh_token',
                refresh_token=token_decrypted.refresh_token
            )
            
            # Store new token
            token_data = TokenData(
                provider=provider,
                access_token=new_token['access_token'],
                refresh_token=new_token.get('refresh_token', token_decrypted.refresh_token),
                token_type=new_token.get('token_type', 'Bearer'),
                expires_at=datetime.utcnow() + timedelta(seconds=new_token.get('expires_in', 3600)),
                scope=new_token.get('scope', '').split(' ') if new_token.get('scope') else token_decrypted.scope,
                xero_tenant_id=xero_tenant_id
            )
            await self.token_service.store_token(user_id, token_data)
            
            return True
            
        except Exception:
            return False
    
    async def disconnect_provider(
        self,
        user_id: UUID,
        provider: str,
        xero_tenant_id: Optional[str] = None
    ) -> bool:
        """
        Disconnect OAuth provider by deleting tokens.
        
        Args:
            user_id: User ID
            provider: OAuth provider
            xero_tenant_id: Optional Xero tenant ID
            
        Returns:
            True if disconnected, False otherwise
        """
        return await self.token_service.delete_token(user_id, provider, xero_tenant_id)


def get_oauth_service(db: Session) -> OAuthService:
    """
    Factory function to create OAuthService instance.
    
    Args:
        db: Database session
        
    Returns:
        OAuthService instance
    """
    return OAuthService(db)
