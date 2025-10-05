"""
Authentication Middleware.

This middleware validates session tokens for protected routes.
It decodes JWT tokens, validates sessions in database, and attaches
user information to request state.
"""

from typing import Callable, Optional
from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.session_service import SessionService
from app.models.user import User
from jose import JWTError, jwt
from app.config import get_settings


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Authentication middleware for session validation.
    
    This middleware:
    1. Extracts session token from httpOnly cookie
    2. Decodes and validates JWT token
    3. Validates session in database
    4. Updates session activity timestamp
    5. Attaches user object to request.state
    
    Public routes (no authentication required):
    - /api/auth/google/login
    - /api/auth/google/callback
    - /api/auth/xero/callback
    - /docs, /openapi.json, /redoc
    - /health
    
    All other /api/* routes require authentication.
    """
    
    # Routes that don't require authentication
    PUBLIC_ROUTES = {
        "/api/auth/google/login",
        "/api/auth/google/callback",
        "/api/auth/xero/callback",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/health"
    }
    
    def __init__(self, app):
        super().__init__(app)
        self.settings = get_settings()
        self.session_service = SessionService()
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request through authentication middleware.
        
        Args:
            request: FastAPI request object
            call_next: Next middleware or route handler
            
        Returns:
            Response from next handler or 401 if authentication fails
        """
        # Skip authentication for public routes
        if self._is_public_route(request.url.path):
            return await call_next(request)
        
        # Skip authentication for non-API routes (static files, etc.)
        if not request.url.path.startswith("/api/"):
            return await call_next(request)
        
        # Get session token from cookie
        session_token = request.cookies.get("session_token")
        if not session_token:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Not authenticated (no session token)"}
            )
        
        # Validate session and attach user to request
        db = SessionLocal()
        try:
            # Decode JWT token
            try:
                payload = jwt.decode(
                    session_token,
                    self.settings.JWT_SECRET_KEY,
                    algorithms=[self.settings.JWT_ALGORITHM]
                )
                user_id = payload.get("user_id")
                session_id = payload.get("session_id")
                
                if not user_id or not session_id:
                    return JSONResponse(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        content={"detail": "Invalid token payload"}
                    )
                    
            except JWTError as e:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": f"Invalid token: {str(e)}"}
                )
            
            # Validate session in database
            session = await self.session_service.validate_session(
                session_token=session_token,
                db=db
            )
            
            if not session:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid or expired session"}
                )
            
            # Get user from database
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "User not found"}
                )
            
            if not user.is_active:
                return JSONResponse(
                    status_code=status.HTTP_403_FORBIDDEN,
                    content={"detail": "User account is inactive"}
                )
            
            # Attach user to request state
            request.state.user = user
            request.state.session = session
            
            # Process request
            response = await call_next(request)
            return response
            
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"detail": f"Authentication error: {str(e)}"}
            )
        finally:
            db.close()
    
    def _is_public_route(self, path: str) -> bool:
        """
        Check if route is public (no authentication required).
        
        Args:
            path: Request path
            
        Returns:
            True if route is public, False otherwise
        """
        return path in self.PUBLIC_ROUTES or path.startswith("/static/")
