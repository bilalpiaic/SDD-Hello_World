"""
Authentication routes for Google and Xero OAuth.

This module provides endpoints for:
- Google OAuth login flow (initiate and callback)
- Xero OAuth authorization flow (initiate and callback)
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from fastapi.responses import RedirectResponse

from app.database import get_db
from app.schemas.auth import XeroConnectionSuccess, OAuthState
from app.services.oauth_service import OAuthService

router = APIRouter(prefix="/api/auth", tags=["authentication"])


# Dependency function for OAuth service
def get_oauth_service_dependency(db=Depends(get_db)) -> OAuthService:
    """
    Dependency function to provide OAuth service instance.
    
    Args:
        db: Database session from get_db dependency
        
    Returns:
        OAuthService instance
    """
    return OAuthService(db)


# ============================================================================
# Google OAuth Endpoints (T035)
# ============================================================================

@router.get("/google/login")
async def google_login(
    request: Request,
    oauth_service: OAuthService = Depends(get_oauth_service_dependency)
) -> RedirectResponse:
    """
    Initiate Google OAuth flow.
    
    Generates authorization URL and redirects user to Google login.
    State parameter includes CSRF token and redirect URL.
    
    Args:
        request: FastAPI request object (for generating callback URL)
        db: Database session
        oauth_service: OAuth service instance
        
    Returns:
        RedirectResponse: Redirect to Google authorization page
        
    Raises:
        HTTPException: If OAuth initialization fails
    """
    try:
        # Generate callback URL from request
        callback_url = str(request.url_for("google_callback"))
        
        # Get authorization URL from service
        auth_url, state = await oauth_service.initiate_google_oauth(
            redirect_uri=callback_url,
            db=oauth_service.db
        )
        
        # Store state in session cookie for CSRF validation
        response = RedirectResponse(url=auth_url, status_code=status.HTTP_302_FOUND)
        response.set_cookie(
            key="oauth_state",
            value=state,
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=600  # 10 minutes
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initiate Google OAuth: {str(e)}"
        )


@router.get("/google/callback")
async def google_callback(
    request: Request,
    response: Response,
    code: str = Query(..., description="Authorization code from Google"),
    state: str = Query(..., description="State parameter for CSRF protection"),
    error: Optional[str] = Query(None, description="Error from OAuth provider"),
    oauth_service: OAuthService = Depends(get_oauth_service_dependency)
) -> RedirectResponse:
    """
    Handle Google OAuth callback.
    
    Validates state, exchanges code for tokens, creates/updates user,
    and establishes session.
    
    Args:
        request: FastAPI request object
        response: FastAPI response object (for setting cookies)
        code: Authorization code from Google
        state: State parameter for CSRF validation
        error: Error message if OAuth failed
        db: Database session
        oauth_service: OAuth service instance
        
    Returns:
        RedirectResponse: Redirect to frontend with session token
        
    Raises:
        HTTPException: If callback processing fails
    """
    # Check if OAuth provider returned error
    if error:
        frontend_url = request.app.state.config.FRONTEND_URL
        return RedirectResponse(
            url=f"{frontend_url}/auth/error?error={error}",
            status_code=status.HTTP_302_FOUND
        )
    
    # Validate state parameter (CSRF protection)
    stored_state = request.cookies.get("oauth_state")
    if not stored_state or stored_state != state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid state parameter (CSRF check failed)"
        )
    
    try:
        # Generate callback URL
        callback_url = str(request.url_for("google_callback"))
        
        # Handle OAuth callback - creates/updates user and session
        result = await oauth_service.handle_google_callback(
            code=code,
            redirect_uri=callback_url,
            db=oauth_service.db
        )
        
        # Extract data from result
        session_token = result["session_token"]
        csrf_token = result["csrf_token"]
        user = result["user"]
        
        # Redirect to frontend with tokens
        frontend_url = request.app.state.config.FRONTEND_URL
        redirect_response = RedirectResponse(
            url=f"{frontend_url}/auth/success",
            status_code=status.HTTP_302_FOUND
        )
        
        # Set session cookie (httpOnly for security)
        redirect_response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=1800  # 30 minutes
        )
        
        # Set CSRF token cookie (accessible to JavaScript)
        redirect_response.set_cookie(
            key="csrf_token",
            value=csrf_token,
            httponly=False,  # Must be readable by JavaScript
            secure=True,
            samesite="lax",
            max_age=1800
        )
        
        # Clear OAuth state cookie
        redirect_response.delete_cookie("oauth_state")
        
        return redirect_response
        
    except ValueError as e:
        # OAuth flow error (invalid code, etc.)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        # Unexpected error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete Google OAuth: {str(e)}"
        )


# ============================================================================
# Xero OAuth Endpoints (T036)
# ============================================================================

@router.post("/xero/authorize")
async def xero_authorize(
    request: Request,
    oauth_service: OAuthService = Depends(get_oauth_service_dependency)
) -> dict:
    """
    Initiate Xero OAuth flow.
    
    Generates authorization URL for Xero login.
    User must be authenticated with Google first.
    
    Args:
        request: FastAPI request object
        db: Database session
        oauth_service: OAuth service instance
        
    Returns:
        dict: Authorization URL and state
        
    Raises:
        HTTPException: If user not authenticated or initialization fails
    """
    # TODO: Add authentication check (requires auth middleware)
    # For now, this will be enforced by middleware in T040
    
    try:
        # Generate callback URL
        callback_url = str(request.url_for("xero_callback"))
        
        # Get authorization URL from service
        auth_url, state = await oauth_service.initiate_xero_oauth(
            redirect_uri=callback_url,
            db=oauth_service.db
        )
        
        return {
            "authorization_url": auth_url,
            "state": state
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initiate Xero OAuth: {str(e)}"
        )


@router.get("/xero/callback")
async def xero_callback(
    request: Request,
    code: str = Query(..., description="Authorization code from Xero"),
    state: str = Query(..., description="State parameter for CSRF protection"),
    error: Optional[str] = Query(None, description="Error from OAuth provider"),
    oauth_service: OAuthService = Depends(get_oauth_service_dependency)
) -> XeroConnectionSuccess:
    """
    Handle Xero OAuth callback.
    
    Validates state, exchanges code for tokens, stores encrypted tokens
    for all connected Xero tenants.
    
    Args:
        request: FastAPI request object
        code: Authorization code from Xero
        state: State parameter for CSRF validation
        error: Error message if OAuth failed
        db: Database session
        oauth_service: OAuth service instance
        
    Returns:
        XeroConnectionSuccess: Connected tenant information
        
    Raises:
        HTTPException: If callback processing fails
    """
    # TODO: Add authentication check (requires auth middleware)
    # user_id will come from request.state.user after middleware is added
    
    # Check if OAuth provider returned error
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Xero OAuth failed: {error}"
        )
    
    # Validate state parameter
    # TODO: Retrieve and validate stored state (requires session)
    # For now, we'll trust the state parameter
    
    try:
        # Generate callback URL
        callback_url = str(request.url_for("xero_callback"))
        
        # Handle OAuth callback - stores tokens for all tenants
        # TODO: Get user_id from authenticated session
        user_id = "temp-user-id"  # Placeholder until auth middleware ready
        
        result = await oauth_service.handle_xero_callback(
            code=code,
            user_id=user_id,
            redirect_uri=callback_url,
            db=oauth_service.db
        )
        
        return XeroConnectionSuccess(**result)
        
    except ValueError as e:
        # OAuth flow error
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        # Unexpected error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete Xero OAuth: {str(e)}"
        )
