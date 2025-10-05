"""
Session management routes.

This module provides endpoints for:
- Getting current session information
- Logging out (session termination)
"""

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.database import get_db
from app.schemas.auth import SessionInfo, LogoutResponse
from app.services.session_service import SessionService
from app.models.user import User

router = APIRouter(prefix="/api/auth", tags=["session"])


# Dependency function for Session service
def get_session_service_dependency(db=Depends(get_db)) -> SessionService:
    """
    Dependency function to provide Session service instance.
    
    Args:
        db: Database session from get_db dependency
        
    Returns:
        SessionService instance
    """
    return SessionService(db)


# ============================================================================
# Session Endpoints (T037)
# ============================================================================

@router.get("/session", response_model=SessionInfo)
async def get_session(
    request: Request,
    session_service: SessionService = Depends(get_session_service_dependency)
) -> SessionInfo:
    """
    Get current session information.
    
    Returns user information and session details for authenticated user.
    Session token is read from httpOnly cookie.
    
    Args:
        request: FastAPI request object (contains cookies)
        db: Database session
        session_service: Session service instance
        
    Returns:
        SessionInfo: Current user and session data
        
    Raises:
        HTTPException: If session invalid or expired
    """
    # Get session token from cookie
    session_token = request.cookies.get("session_token")
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated (no session token)"
        )
    
    try:
        # Validate session and get user
        session = await session_service.validate_session(
            session_token=session_token,
            db=session_service.db
        )
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session"
            )
        
        # Get user from session
        user = session_service.db.query(User).filter(User.id == session.user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Build response
        return SessionInfo(
            user={
                "id": str(user.id),
                "email": user.email,
                "display_name": user.display_name,
                "avatar_url": user.avatar_url
            },
            expires_at=session.expires_at,
            last_activity_at=session.last_activity_at
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Unexpected error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session: {str(e)}"
        )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    request: Request,
    response: Response,
    session_service: SessionService = Depends(get_session_service_dependency)
) -> LogoutResponse:
    """
    Logout current user.
    
    Revokes session and clears cookies.
    
    Args:
        request: FastAPI request object (contains cookies)
        response: FastAPI response object (for clearing cookies)
        db: Database session
        session_service: Session service instance
        
    Returns:
        LogoutResponse: Logout confirmation
        
    Raises:
        HTTPException: If logout fails
    """
    # Get session token from cookie
    session_token = request.cookies.get("session_token")
    
    # If no session token, user already logged out
    if not session_token:
        response.delete_cookie("session_token")
        response.delete_cookie("csrf_token")
        return LogoutResponse(
            success=True,
            message="Already logged out"
        )
    
    try:
        # Revoke session in database
        success = await session_service.revoke_session(
            session_token=session_token,
            db=session_service.db
        )
        
        # Clear cookies even if session not found
        response.delete_cookie("session_token")
        response.delete_cookie("csrf_token")
        
        return LogoutResponse(
            success=True,
            message="Logged out successfully"
        )
        
    except Exception as e:
        # Clear cookies even on error
        response.delete_cookie("session_token")
        response.delete_cookie("csrf_token")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to logout: {str(e)}"
        )
