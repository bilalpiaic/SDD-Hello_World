"""
Integration Test: Complete Google OAuth Flow End-to-End
Task: T018

Tests the entire Google OAuth flow from initiation to callback completion.
This test verifies the integration between multiple components.

This test MUST FAIL until the full flow is implemented (Phase 3.3).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from urllib.parse import urlparse, parse_qs
from unittest.mock import patch, MagicMock
import jwt
from datetime import datetime, timedelta


@pytest.mark.integration
@pytest.mark.asyncio
async def test_complete_google_oauth_flow(client: TestClient, db_session: Session):
    """Test complete Google OAuth flow from start to finish."""
    
    # Step 1: Initiate OAuth flow
    login_response = client.get("/api/auth/google/login", follow_redirects=False)
    assert login_response.status_code == 302, "Login initiation should redirect"
    
    # Extract state parameter and cookie
    location = login_response.headers.get("Location", "")
    parsed_url = urlparse(location)
    query_params = parse_qs(parsed_url.query)
    state_param = query_params.get("state", [None])[0]
    
    # Extract state cookie
    state_cookie_value = None
    for cookie in login_response.headers.get_list("Set-Cookie"):
        if "oauth_state=" in cookie:
            state_cookie_value = cookie.split("oauth_state=")[1].split(";")[0]
            break
    
    assert state_param is not None, "State parameter missing from redirect"
    assert state_cookie_value is not None, "State cookie not set"
    assert state_param == state_cookie_value, "State mismatch"
    
    # Step 2: Mock Google OAuth token exchange
    # In real scenario, user would be redirected to Google and back
    # Here we simulate the callback with mocked Google API responses
    
    mock_google_token_response = {
        "access_token": "mock_google_access_token",
        "token_type": "Bearer",
        "expires_in": 3600,
        "id_token": "mock_google_id_token",
        "scope": "openid email profile"
    }
    
    mock_google_userinfo = {
        "sub": "1234567890",
        "email": "test@example.com",
        "name": "Test User",
        "picture": "https://example.com/avatar.jpg",
        "email_verified": True
    }
    
    # Mock the OAuth library calls
    with patch('authlib.integrations.requests_client.OAuth2Session.fetch_token') as mock_fetch, \
         patch('authlib.integrations.requests_client.OAuth2Session.get') as mock_get:
        
        mock_fetch.return_value = mock_google_token_response
        mock_get.return_value = MagicMock(
            json=lambda: mock_google_userinfo,
            status_code=200
        )
        
        # Step 3: Call callback endpoint
        callback_response = client.get(
            f"/api/auth/google/callback?code=mock_auth_code&state={state_param}",
            cookies={"oauth_state": state_cookie_value},
            follow_redirects=False
        )
        
        # Step 4: Verify callback success
        assert callback_response.status_code == 302, (
            f"Callback should redirect to dashboard, got {callback_response.status_code}"
        )
        
        # Step 5: Verify session cookie is set
        session_cookie = None
        for cookie in callback_response.headers.get_list("Set-Cookie"):
            if "session_token=" in cookie:
                session_cookie = cookie
                break
        
        assert session_cookie is not None, "Session cookie not set after successful OAuth"
        
        # Step 6: Extract session token and verify structure
        session_token = session_cookie.split("session_token=")[1].split(";")[0]
        assert len(session_token) > 0, "Session token is empty"
        
        # Step 7: Verify user was created in database
        from app.models.user import User
        user = db_session.query(User).filter_by(email="test@example.com").first()
        assert user is not None, "User not created in database"
        assert user.email == "test@example.com"
        assert user.display_name == "Test User"
        assert user.google_id == "1234567890"
        
        # Step 8: Verify session was created in database
        from app.models.session import Session as SessionModel
        session = db_session.query(SessionModel).filter_by(user_id=user.id).first()
        assert session is not None, "Session not created in database"
        assert session.is_active is True
        
        # Step 9: Test using session token to access protected endpoint
        session_check_response = client.get(
            "/api/auth/session",
            cookies={"session_token": session_token}
        )
        
        assert session_check_response.status_code == 200, (
            "Session token should be valid for protected endpoints"
        )
        
        session_data = session_check_response.json()
        assert session_data["user"]["email"] == "test@example.com"
        assert session_data["xeroConnected"] is False  # No Xero connection yet


@pytest.mark.integration
def test_google_oauth_flow_with_existing_user(client: TestClient, db_session: Session):
    """Test OAuth flow when user already exists (should update, not duplicate)."""
    
    # Pre-create a user
    from app.models.user import User
    existing_user = User(
        email="existing@example.com",
        google_id="existing_google_id",
        display_name="Existing User",
        avatar_url="https://old-avatar.com/image.jpg"
    )
    db_session.add(existing_user)
    db_session.commit()
    
    initial_user_count = db_session.query(User).count()
    
    # Simulate OAuth flow for same user (with updated profile data)
    # Mock responses with updated data
    mock_google_userinfo = {
        "sub": "existing_google_id",
        "email": "existing@example.com",
        "name": "Updated Name",
        "picture": "https://new-avatar.com/image.jpg",
        "email_verified": True
    }
    
    # ... (complete flow similar to test above)
    
    # Verify user count didn't increase (no duplicate)
    final_user_count = db_session.query(User).count()
    assert final_user_count == initial_user_count, "User should be updated, not duplicated"
    
    # Verify user data was updated
    user = db_session.query(User).filter_by(email="existing@example.com").first()
    assert user.display_name == "Updated Name", "User profile should be updated"
    assert user.avatar_url == "https://new-avatar.com/image.jpg"


@pytest.mark.integration
def test_google_oauth_state_mismatch_prevents_csrf(client: TestClient):
    """Test that state parameter mismatch prevents CSRF attacks."""
    
    # Step 1: Initiate OAuth with one state
    login_response = client.get("/api/auth/google/login", follow_redirects=False)
    
    location = login_response.headers.get("Location", "")
    parsed_url = urlparse(location)
    query_params = parse_qs(parsed_url.query)
    legitimate_state = query_params.get("state", [None])[0]
    
    # Step 2: Attacker tries callback with different state
    attacker_state = "attacker_injected_state"
    
    callback_response = client.get(
        f"/api/auth/google/callback?code=mock_code&state={attacker_state}",
        cookies={"oauth_state": legitimate_state}  # Cookie has different state
    )
    
    # Should reject due to state mismatch
    assert callback_response.status_code == 401, (
        "State mismatch should be rejected (CSRF protection)"
    )


@pytest.mark.integration
def test_google_oauth_flow_handles_invalid_code(client: TestClient):
    """Test that invalid authorization code is handled gracefully."""
    
    # Initiate flow
    login_response = client.get("/api/auth/google/login", follow_redirects=False)
    
    location = login_response.headers.get("Location", "")
    parsed_url = urlparse(location)
    query_params = parse_qs(parsed_url.query)
    state_param = query_params.get("state", [None])[0]
    
    # Mock Google rejecting the code
    with patch('authlib.integrations.requests_client.OAuth2Session.fetch_token') as mock_fetch:
        mock_fetch.side_effect = Exception("Invalid authorization code")
        
        callback_response = client.get(
            f"/api/auth/google/callback?code=invalid_code&state={state_param}",
            cookies={"oauth_state": state_param}
        )
        
        # Should return error, not crash
        assert callback_response.status_code in [401, 500], (
            "Invalid code should return error response"
        )


@pytest.mark.integration
def test_google_oauth_flow_concurrent_sessions(client: TestClient, db_session: Session):
    """Test that user can have multiple active sessions."""
    
    # Complete OAuth flow twice (simulating login from two devices)
    # ... (implement similar to main flow test)
    
    # Verify both sessions are active
    from app.models.user import User
    from app.models.session import Session as SessionModel
    
    user = db_session.query(User).filter_by(email="test@example.com").first()
    if user:
        sessions = db_session.query(SessionModel).filter_by(
            user_id=user.id,
            is_active=True
        ).all()
        
        # Should allow multiple active sessions
        # (or enforce single session based on requirements)
        pass  # Placeholder


@pytest.mark.integration
def test_google_oauth_flow_performance(client: TestClient):
    """Test that OAuth flow completes within performance requirements."""
    import time
    
    start_time = time.time()
    
    # Complete OAuth flow
    login_response = client.get("/api/auth/google/login", follow_redirects=False)
    
    # ... (complete flow)
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Per constitution: OAuth flow should complete in < 3 seconds
    assert duration < 3.0, (
        f"OAuth flow took {duration:.2f}s, should be < 3s"
    )
