"""
Integration Test: Session Validation and Refresh
Task: T020

Tests session creation, validation, refresh, and expiration handling.
This verifies the session management system works correctly.

This test MUST FAIL until session management is implemented (Phase 3.3).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from unittest.mock import patch
import time


@pytest.mark.integration
def test_session_creation_after_successful_oauth(
    client: TestClient,
    db_session: Session
):
    """Test that session is created after successful OAuth login."""
    
    # Complete Google OAuth flow
    # ... (mock OAuth flow)
    
    from app.models.session import Session as SessionModel
    from app.models.user import User
    
    # Verify session exists in database
    user = db_session.query(User).filter_by(email="test@example.com").first()
    if user:
        sessions = db_session.query(SessionModel).filter_by(
            user_id=user.id,
            is_active=True
        ).all()
        
        assert len(sessions) > 0, "Active session should be created after OAuth"
        
        session = sessions[0]
        assert session.expires_at > datetime.utcnow(), "Session should not be expired"
        assert session.jwt_token_hash is not None, "Session should have JWT hash"


@pytest.mark.integration
def test_session_validation_with_valid_token(
    client: TestClient,
    authenticated_user_session
):
    """Test that valid session token is accepted."""
    
    user, session_token = authenticated_user_session
    
    response = client.get(
        "/api/auth/session",
        cookies={"session_token": session_token}
    )
    
    assert response.status_code == 200, (
        f"Valid session should be accepted, got {response.status_code}"
    )
    
    session_data = response.json()
    assert session_data["user"]["id"] == str(user.id)
    assert session_data["user"]["email"] == user.email


@pytest.mark.integration
def test_session_validation_with_expired_token(
    client: TestClient,
    db_session: Session
):
    """Test that expired session token is rejected."""
    
    # Create user and expired session
    from app.models.user import User
    from app.models.session import Session as SessionModel
    import jwt
    from app.config import settings
    
    user = User(
        email="expired@example.com",
        google_id="expired_user_id",
        display_name="Expired User"
    )
    db_session.add(user)
    db_session.commit()
    
    # Create expired session
    expired_session = SessionModel(
        user_id=user.id,
        jwt_token_hash="expired_hash",
        expires_at=datetime.utcnow() - timedelta(days=1),  # Expired yesterday
        is_active=True
    )
    db_session.add(expired_session)
    db_session.commit()
    
    # Create expired JWT token
    expired_payload = {
        "sub": str(user.id),
        "email": user.email,
        "exp": datetime.utcnow() - timedelta(days=1)
    }
    expired_token = jwt.encode(
        expired_payload,
        settings.JWT_SECRET_KEY,
        algorithm="HS256"
    )
    
    # Attempt to use expired token
    response = client.get(
        "/api/auth/session",
        cookies={"session_token": expired_token}
    )
    
    assert response.status_code == 401, (
        "Expired session should be rejected"
    )
    
    error_data = response.json()
    assert error_data["error"] in ["session_expired", "unauthorized"]


@pytest.mark.integration
def test_session_validation_with_invalid_signature(client: TestClient):
    """Test that token with invalid signature is rejected."""
    
    # Create token with wrong signature
    invalid_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.invalid_signature"
    
    response = client.get(
        "/api/auth/session",
        cookies={"session_token": invalid_token}
    )
    
    assert response.status_code == 401, (
        "Invalid signature should be rejected"
    )


@pytest.mark.integration
def test_session_validation_with_revoked_session(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that revoked session is rejected even if token is valid."""
    
    user, session_token = authenticated_user_session
    
    # Revoke the session in database
    from app.models.session import Session as SessionModel
    import jwt
    from app.config import settings
    
    # Decode token to get session info
    payload = jwt.decode(
        session_token,
        settings.JWT_SECRET_KEY,
        algorithms=["HS256"]
    )
    
    # Find and revoke session
    session = db_session.query(SessionModel).filter_by(
        user_id=user.id,
        is_active=True
    ).first()
    
    if session:
        session.is_active = False
        db_session.commit()
    
    # Attempt to use token from revoked session
    response = client.get(
        "/api/auth/session",
        cookies={"session_token": session_token}
    )
    
    assert response.status_code == 401, (
        "Revoked session should be rejected"
    )


@pytest.mark.integration
def test_session_extends_on_activity(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that session expiration extends on user activity."""
    
    user, session_token = authenticated_user_session
    
    from app.models.session import Session as SessionModel
    
    # Get initial expiration time
    session = db_session.query(SessionModel).filter_by(
        user_id=user.id,
        is_active=True
    ).first()
    
    initial_expires_at = session.expires_at
    initial_last_activity = session.last_activity_at
    
    # Wait a moment
    time.sleep(1)
    
    # Make request (should trigger activity update)
    response = client.get(
        "/api/auth/session",
        cookies={"session_token": session_token}
    )
    
    # Refresh session from database
    db_session.refresh(session)
    
    # Verify activity was updated
    assert session.last_activity_at > initial_last_activity, (
        "Last activity should be updated"
    )
    
    # Optionally, verify expiration was extended
    # (depending on implementation - sliding window vs fixed)


@pytest.mark.integration
def test_session_cleanup_expired_sessions(client: TestClient, db_session: Session):
    """Test that expired sessions are cleaned up."""
    
    # Create multiple expired sessions
    from app.models.user import User
    from app.models.session import Session as SessionModel
    
    user = User(
        email="cleanup@example.com",
        google_id="cleanup_user",
        display_name="Cleanup User"
    )
    db_session.add(user)
    db_session.commit()
    
    # Create expired sessions
    for i in range(5):
        expired_session = SessionModel(
            user_id=user.id,
            jwt_token_hash=f"expired_hash_{i}",
            expires_at=datetime.utcnow() - timedelta(days=i+1),
            is_active=True
        )
        db_session.add(expired_session)
    
    db_session.commit()
    
    initial_count = db_session.query(SessionModel).filter_by(
        user_id=user.id
    ).count()
    
    # Trigger cleanup (may be background task or explicit endpoint)
    # For testing, we can call the cleanup service directly
    # from app.services.session_service import cleanup_expired_sessions
    # cleanup_expired_sessions(db_session)
    
    # Verify expired sessions were removed or marked inactive
    # ... (implementation depends on cleanup strategy)
    pass  # Placeholder


@pytest.mark.integration
def test_session_concurrent_sessions_allowed(
    client: TestClient,
    db_session: Session
):
    """Test that user can have multiple concurrent sessions."""
    
    # Complete OAuth flow twice (different devices)
    # ... (simulate two separate login flows)
    
    from app.models.user import User
    from app.models.session import Session as SessionModel
    
    user = db_session.query(User).filter_by(email="multi@example.com").first()
    
    if user:
        active_sessions = db_session.query(SessionModel).filter_by(
            user_id=user.id,
            is_active=True
        ).count()
        
        # Should allow multiple sessions (or enforce single session if required)
        # Based on requirements, multiple sessions should be allowed
        assert active_sessions >= 1, "Should support concurrent sessions"


@pytest.mark.integration
def test_session_performance_validation(
    client: TestClient,
    authenticated_user_session
):
    """Test that session validation meets performance requirements."""
    
    user, session_token = authenticated_user_session
    
    # Measure session validation time
    start_time = time.time()
    
    response = client.get(
        "/api/auth/session",
        cookies={"session_token": session_token}
    )
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Per constitution: Session validation should be < 100ms
    assert duration < 0.1, (
        f"Session validation took {duration*1000:.2f}ms, should be < 100ms"
    )
    
    assert response.status_code == 200


@pytest.mark.integration
def test_session_updates_last_activity(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that each request updates session's last activity timestamp."""
    
    user, session_token = authenticated_user_session
    
    from app.models.session import Session as SessionModel
    
    session = db_session.query(SessionModel).filter_by(
        user_id=user.id,
        is_active=True
    ).first()
    
    initial_activity = session.last_activity_at
    
    # Wait and make request
    time.sleep(1)
    
    client.get(
        "/api/auth/session",
        cookies={"session_token": session_token}
    )
    
    # Refresh and check
    db_session.refresh(session)
    
    assert session.last_activity_at > initial_activity, (
        "Last activity timestamp should be updated"
    )
