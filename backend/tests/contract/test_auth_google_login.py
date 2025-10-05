"""
Contract Test: GET /api/auth/google/login
Task: T012

Tests the Google OAuth login initiation endpoint.
Expected behavior: 302 redirect to Google OAuth with state cookie.

This test MUST FAIL until the endpoint is implemented (Phase 3.3).
"""

import pytest
from fastapi.testclient import TestClient
from urllib.parse import urlparse, parse_qs


@pytest.mark.contract
def test_google_login_returns_302_redirect(client: TestClient):
    """Test that Google login endpoint returns 302 redirect."""
    response = client.get("/api/auth/google/login", follow_redirects=False)
    
    assert response.status_code == 302, (
        f"Expected 302 redirect, got {response.status_code}. "
        f"Endpoint not implemented yet (expected for TDD)."
    )


@pytest.mark.contract
def test_google_login_redirects_to_google_oauth(client: TestClient):
    """Test that redirect location is Google OAuth URL."""
    response = client.get("/api/auth/google/login", follow_redirects=False)
    
    assert "Location" in response.headers, "Location header missing"
    location = response.headers["Location"]
    
    # Parse the redirect URL
    parsed_url = urlparse(location)
    assert parsed_url.netloc == "accounts.google.com", (
        f"Expected redirect to accounts.google.com, got {parsed_url.netloc}"
    )
    assert "/o/oauth2/v2/auth" in parsed_url.path, (
        f"Expected OAuth path, got {parsed_url.path}"
    )


@pytest.mark.contract
def test_google_login_includes_required_oauth_parameters(client: TestClient):
    """Test that OAuth redirect includes all required parameters."""
    response = client.get("/api/auth/google/login", follow_redirects=False)
    
    location = response.headers.get("Location", "")
    parsed_url = urlparse(location)
    query_params = parse_qs(parsed_url.query)
    
    # Required OAuth 2.0 parameters
    required_params = ["client_id", "redirect_uri", "response_type", "scope", "state"]
    
    for param in required_params:
        assert param in query_params, (
            f"Missing required OAuth parameter: {param}"
        )
    
    # Verify response_type is 'code' (authorization code flow)
    assert query_params["response_type"][0] == "code", (
        "Expected response_type=code for authorization code flow"
    )
    
    # Verify scope includes required Google scopes
    scopes = query_params["scope"][0].split()
    assert "openid" in scopes, "Missing required 'openid' scope"
    assert "email" in scopes or "https://www.googleapis.com/auth/userinfo.email" in scopes, (
        "Missing required 'email' scope"
    )
    assert "profile" in scopes or "https://www.googleapis.com/auth/userinfo.profile" in scopes, (
        "Missing required 'profile' scope"
    )


@pytest.mark.contract
def test_google_login_sets_state_cookie(client: TestClient):
    """Test that state cookie is set for CSRF protection."""
    response = client.get("/api/auth/google/login", follow_redirects=False)
    
    # Check for Set-Cookie header
    set_cookie_headers = response.headers.get_list("Set-Cookie")
    assert len(set_cookie_headers) > 0, "No cookies set"
    
    # Find state cookie
    state_cookie = None
    for cookie in set_cookie_headers:
        if "oauth_state=" in cookie:
            state_cookie = cookie
            break
    
    assert state_cookie is not None, "oauth_state cookie not set"
    
    # Verify cookie security attributes
    assert "HttpOnly" in state_cookie, "Cookie missing HttpOnly flag"
    assert "SameSite=Lax" in state_cookie or "SameSite=Strict" in state_cookie, (
        "Cookie missing SameSite protection"
    )
    assert "Path=/" in state_cookie, "Cookie missing Path attribute"


@pytest.mark.contract
def test_google_login_state_matches_cookie(client: TestClient):
    """Test that state parameter in URL matches state cookie value."""
    response = client.get("/api/auth/google/login", follow_redirects=False)
    
    # Extract state from redirect URL
    location = response.headers.get("Location", "")
    parsed_url = urlparse(location)
    query_params = parse_qs(parsed_url.query)
    url_state = query_params.get("state", [None])[0]
    
    # Extract state from cookie
    set_cookie_headers = response.headers.get_list("Set-Cookie")
    cookie_state = None
    for cookie in set_cookie_headers:
        if "oauth_state=" in cookie:
            # Extract value between oauth_state= and first semicolon
            cookie_state = cookie.split("oauth_state=")[1].split(";")[0]
            break
    
    assert url_state is not None, "State parameter missing from redirect URL"
    assert cookie_state is not None, "State cookie value missing"
    assert url_state == cookie_state, (
        f"State mismatch: URL state={url_state}, Cookie state={cookie_state}"
    )


@pytest.mark.contract
def test_google_login_includes_pkce_challenge(client: TestClient):
    """Test that PKCE code_challenge is included for enhanced security."""
    response = client.get("/api/auth/google/login", follow_redirects=False)
    
    location = response.headers.get("Location", "")
    parsed_url = urlparse(location)
    query_params = parse_qs(parsed_url.query)
    
    # PKCE parameters (optional but recommended)
    assert "code_challenge" in query_params, (
        "Missing code_challenge for PKCE (recommended for security)"
    )
    assert "code_challenge_method" in query_params, (
        "Missing code_challenge_method for PKCE"
    )
    
    # Verify method is S256 (SHA-256)
    assert query_params["code_challenge_method"][0] == "S256", (
        "Expected code_challenge_method=S256 for PKCE"
    )


@pytest.mark.contract
@pytest.mark.asyncio
async def test_google_login_error_handling(client: TestClient):
    """Test error handling when OAuth configuration is invalid."""
    # This test will be more relevant once we can mock configuration errors
    # For now, just ensure the endpoint doesn't crash with malformed requests
    
    response = client.get("/api/auth/google/login?invalid_param=test")
    
    # Should still redirect even with extra parameters
    assert response.status_code in [302, 500], (
        "Endpoint should handle gracefully or redirect"
    )
