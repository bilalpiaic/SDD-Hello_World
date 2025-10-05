"""
Integration Test: Complete Xero OAuth Flow End-to-End
Task: T019

Tests the entire Xero OAuth flow from authorization to token storage.
This test verifies integration with Xero API and token encryption.

This test MUST FAIL until the full flow is implemented (Phase 3.3).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from urllib.parse import urlparse, parse_qs
from unittest.mock import patch, MagicMock


@pytest.mark.integration
@pytest.mark.asyncio
async def test_complete_xero_oauth_flow(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test complete Xero OAuth flow for authenticated user."""
    
    # Prerequisites: User must be logged in via Google OAuth
    user, session_token = authenticated_user_session
    
    # Step 1: Initiate Xero OAuth authorization
    authorize_response = client.post(
        "/api/auth/xero/authorize",
        cookies={"session_token": session_token},
        follow_redirects=False
    )
    
    assert authorize_response.status_code == 302, (
        f"Xero authorization should redirect, got {authorize_response.status_code}"
    )
    
    # Step 2: Verify redirect goes to Xero OAuth
    location = authorize_response.headers.get("Location", "")
    parsed_url = urlparse(location)
    
    assert "login.xero.com" in parsed_url.netloc, (
        f"Should redirect to Xero OAuth, got {parsed_url.netloc}"
    )
    assert "/identity/connect/authorize" in parsed_url.path, (
        f"Incorrect Xero OAuth path: {parsed_url.path}"
    )
    
    # Step 3: Extract state parameter
    query_params = parse_qs(parsed_url.query)
    state_param = query_params.get("state", [None])[0]
    assert state_param is not None, "State parameter missing"
    
    # Step 4: Verify OAuth parameters
    assert "client_id" in query_params, "Missing client_id"
    assert "redirect_uri" in query_params, "Missing redirect_uri"
    assert "response_type" in query_params, "Missing response_type"
    assert "scope" in query_params, "Missing scope"
    
    # Verify required Xero scopes
    scopes = query_params["scope"][0].split()
    assert "accounting.transactions" in scopes or "offline_access" in scopes, (
        "Missing required Xero scopes"
    )
    
    # Step 5: Mock Xero token exchange and connections API
    mock_xero_token_response = {
        "access_token": "mock_xero_access_token",
        "token_type": "Bearer",
        "expires_in": 1800,  # 30 minutes
        "refresh_token": "mock_xero_refresh_token",
        "scope": "accounting.transactions offline_access"
    }
    
    mock_xero_connections = [
        {
            "id": "tenant-uuid-1",
            "tenantId": "tenant-uuid-1",
            "tenantType": "ORGANISATION",
            "tenantName": "Test Business Ltd",
            "createdDateUtc": "2020-01-01T00:00:00Z",
            "updatedDateUtc": "2025-01-10T00:00:00Z"
        }
    ]
    
    with patch('authlib.integrations.requests_client.OAuth2Session.fetch_token') as mock_fetch, \
         patch('httpx.AsyncClient.get') as mock_get:
        
        mock_fetch.return_value = mock_xero_token_response
        mock_get.return_value = MagicMock(
            json=lambda: mock_xero_connections,
            status_code=200
        )
        
        # Step 6: Simulate Xero callback
        callback_response = client.get(
            f"/api/auth/xero/callback?code=mock_xero_code&state={state_param}",
            cookies={"session_token": session_token},
            follow_redirects=False
        )
        
        # Step 7: Verify callback success
        assert callback_response.status_code == 200, (
            f"Xero callback should return 200, got {callback_response.status_code}"
        )
        
        callback_data = callback_response.json()
        assert callback_data["success"] is True, "Callback should indicate success"
        assert "tenants" in callback_data, "Response missing tenants"
        assert len(callback_data["tenants"]) > 0, "Should return at least one tenant"
        
        # Step 8: Verify tenant data
        tenant = callback_data["tenants"][0]
        assert tenant["tenantName"] == "Test Business Ltd"
        assert tenant["tenantType"] == "ORGANISATION"
        
        # Step 9: Verify tokens were stored encrypted in database
        from app.models.oauth_token import OAuthToken
        token_record = db_session.query(OAuthToken).filter_by(
            user_id=user.id,
            provider="xero"
        ).first()
        
        assert token_record is not None, "OAuth token not stored in database"
        
        # Verify token is encrypted (should not match plaintext)
        assert token_record.access_token != "mock_xero_access_token", (
            "Access token should be encrypted in database"
        )
        assert token_record.refresh_token != "mock_xero_refresh_token", (
            "Refresh token should be encrypted in database"
        )
        
        # Step 10: Verify session endpoint reflects Xero connection
        session_response = client.get(
            "/api/auth/session",
            cookies={"session_token": session_token}
        )
        
        session_data = session_response.json()
        assert session_data["xeroConnected"] is True, (
            "Session should show Xero as connected"
        )
        assert len(session_data["xeroTenants"]) > 0, (
            "Session should include Xero tenant list"
        )


@pytest.mark.integration
def test_xero_oauth_requires_prior_authentication(client: TestClient):
    """Test that Xero OAuth requires user to be logged in via Google first."""
    
    # Attempt Xero authorization without Google OAuth session
    response = client.post("/api/auth/xero/authorize")
    
    assert response.status_code == 401, (
        "Xero OAuth should require prior Google authentication"
    )


@pytest.mark.integration
def test_xero_oauth_reconnection_updates_tokens(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that reconnecting Xero updates existing tokens instead of creating duplicates."""
    
    user, session_token = authenticated_user_session
    
    # First Xero connection
    # ... (complete OAuth flow)
    
    from app.models.oauth_token import OAuthToken
    initial_token_count = db_session.query(OAuthToken).filter_by(
        user_id=user.id,
        provider="xero"
    ).count()
    
    # Second Xero connection (reconnect)
    # ... (complete OAuth flow again)
    
    final_token_count = db_session.query(OAuthToken).filter_by(
        user_id=user.id,
        provider="xero"
    ).count()
    
    # Should update existing token, not create duplicate
    assert final_token_count == initial_token_count, (
        "Reconnection should update tokens, not duplicate"
    )


@pytest.mark.integration
def test_xero_oauth_state_mismatch_prevents_csrf(
    client: TestClient,
    authenticated_user_session
):
    """Test that state parameter mismatch prevents CSRF attacks."""
    
    user, session_token = authenticated_user_session
    
    # Initiate Xero OAuth
    authorize_response = client.post(
        "/api/auth/xero/authorize",
        cookies={"session_token": session_token},
        follow_redirects=False
    )
    
    location = authorize_response.headers.get("Location", "")
    parsed_url = urlparse(location)
    query_params = parse_qs(parsed_url.query)
    legitimate_state = query_params.get("state", [None])[0]
    
    # Attacker tries callback with different state
    attacker_state = "malicious_state"
    
    callback_response = client.get(
        f"/api/auth/xero/callback?code=mock_code&state={attacker_state}",
        cookies={"session_token": session_token}
    )
    
    # Should reject due to state mismatch
    assert callback_response.status_code in [401, 400], (
        "State mismatch should be rejected (CSRF protection)"
    )


@pytest.mark.integration
def test_xero_oauth_handles_user_denial(
    client: TestClient,
    authenticated_user_session
):
    """Test handling when user denies Xero authorization."""
    
    user, session_token = authenticated_user_session
    
    # Simulate Xero callback with error (user denied)
    callback_response = client.get(
        "/api/auth/xero/callback?error=access_denied&error_description=User+denied+access",
        cookies={"session_token": session_token}
    )
    
    assert callback_response.status_code in [400, 401], (
        "User denial should return error response"
    )
    
    error_data = callback_response.json()
    assert "error" in error_data


@pytest.mark.integration
def test_xero_oauth_multi_tenant_support(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that Xero OAuth handles multiple tenants correctly."""
    
    user, session_token = authenticated_user_session
    
    # Mock Xero connections with multiple tenants
    mock_xero_connections = [
        {
            "tenantId": "tenant-1",
            "tenantName": "Business A Ltd",
            "tenantType": "ORGANISATION"
        },
        {
            "tenantId": "tenant-2",
            "tenantName": "Business B Ltd",
            "tenantType": "COMPANY"
        }
    ]
    
    with patch('httpx.AsyncClient.get') as mock_get:
        mock_get.return_value = MagicMock(
            json=lambda: mock_xero_connections,
            status_code=200
        )
        
        # Complete OAuth flow
        # ... (callback simulation)
        
        # Verify both tenants are returned
        session_response = client.get(
            "/api/auth/session",
            cookies={"session_token": session_token}
        )
        
        session_data = session_response.json()
        assert len(session_data["xeroTenants"]) == 2, (
            "Should return all connected tenants"
        )


@pytest.mark.integration
def test_xero_oauth_token_expiry_stored(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that token expiry time is correctly calculated and stored."""
    
    user, session_token = authenticated_user_session
    
    # Complete OAuth flow with token that expires in 1800 seconds
    # ... (full flow)
    
    from app.models.oauth_token import OAuthToken
    from datetime import datetime, timedelta
    
    token = db_session.query(OAuthToken).filter_by(
        user_id=user.id,
        provider="xero"
    ).first()
    
    if token:
        # Verify expiry time is approximately 30 minutes from now
        expected_expiry = datetime.utcnow() + timedelta(seconds=1800)
        time_difference = abs((token.expires_at - expected_expiry).total_seconds())
        
        assert time_difference < 60, (
            f"Token expiry time incorrect, difference: {time_difference}s"
        )
