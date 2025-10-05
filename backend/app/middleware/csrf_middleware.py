"""
CSRF Protection Middleware.

This middleware implements double-submit cookie pattern for CSRF protection.
It validates CSRF tokens for state-changing operations (POST, PUT, DELETE, PATCH).
"""

from typing import Callable
from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class CSRFMiddleware(BaseHTTPMiddleware):
    """
    CSRF protection middleware using double-submit cookie pattern.
    
    This middleware:
    1. Checks state-changing methods (POST, PUT, DELETE, PATCH)
    2. Validates CSRF token from header matches cookie
    3. Skips validation for public routes and GET/HEAD/OPTIONS
    
    CSRF token flow:
    1. Backend sets csrf_token cookie during login
    2. Frontend reads cookie and sends in X-CSRF-Token header
    3. Middleware validates header matches cookie
    
    Public routes (no CSRF protection):
    - /api/auth/google/login (GET)
    - /api/auth/google/callback (GET)
    - /api/auth/xero/callback (GET)
    - /docs, /openapi.json, /redoc
    - /health
    """
    
    # Routes that don't require CSRF protection
    PUBLIC_ROUTES = {
        "/api/auth/google/login",
        "/api/auth/google/callback",
        "/api/auth/xero/callback",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/health"
    }
    
    # HTTP methods that don't require CSRF protection (safe methods)
    SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request through CSRF middleware.
        
        Args:
            request: FastAPI request object
            call_next: Next middleware or route handler
            
        Returns:
            Response from next handler or 403 if CSRF validation fails
        """
        # Skip CSRF validation for safe methods
        if request.method in self.SAFE_METHODS:
            return await call_next(request)
        
        # Skip CSRF validation for public routes
        if self._is_public_route(request.url.path):
            return await call_next(request)
        
        # Skip CSRF validation for non-API routes
        if not request.url.path.startswith("/api/"):
            return await call_next(request)
        
        # Get CSRF token from cookie and header
        csrf_cookie = request.cookies.get("csrf_token")
        csrf_header = request.headers.get("X-CSRF-Token")
        
        # Validate CSRF token exists
        if not csrf_cookie:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": "CSRF token missing from cookie"}
            )
        
        if not csrf_header:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": "CSRF token missing from header"}
            )
        
        # Validate tokens match (double-submit cookie pattern)
        if csrf_cookie != csrf_header:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": "CSRF token validation failed"}
            )
        
        # CSRF validation passed, continue to next handler
        return await call_next(request)
    
    def _is_public_route(self, path: str) -> bool:
        """
        Check if route is public (no CSRF protection required).
        
        Args:
            path: Request path
            
        Returns:
            True if route is public, False otherwise
        """
        return path in self.PUBLIC_ROUTES or path.startswith("/static/")
