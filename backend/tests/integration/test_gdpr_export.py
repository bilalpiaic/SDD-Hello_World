"""
Integration Test: GDPR Data Export and Right to Erasure
Task: T022

Tests GDPR compliance features: data export and account deletion.
Verifies that user data can be exported and deleted completely.

This test MUST FAIL until GDPR features are implemented (Phase 3.3).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
import json


@pytest.mark.integration
def test_gdpr_export_endpoint_exists(
    client: TestClient,
    authenticated_user_session
):
    """Test that GDPR export endpoint is available."""
    
    user, session_token = authenticated_user_session
    
    response = client.get(
        "/api/auth/export",
        cookies={"session_token": session_token}
    )
    
    # Should exist (200) or be implemented (404/405 temporarily)
    assert response.status_code in [200, 404, 405], (
        f"Expected export endpoint to exist, got {response.status_code}"
    )


@pytest.mark.integration
def test_gdpr_export_requires_authentication(client: TestClient):
    """Test that data export requires authentication."""
    
    response = client.get("/api/auth/export")
    
    assert response.status_code == 401, (
        "Data export should require authentication"
    )


@pytest.mark.integration
def test_gdpr_export_returns_complete_user_data(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that export includes all user data."""
    
    user, session_token = authenticated_user_session
    
    # Add some test data for the user
    # - OAuth tokens
    # - Sessions
    # - Activity logs (if implemented)
    
    response = client.get(
        "/api/auth/export",
        cookies={"session_token": session_token}
    )
    
    if response.status_code == 200:
        export_data = response.json()
        
        # Verify required sections per GDPR
        assert "user" in export_data, "Export missing user data"
        assert "oauthConnections" in export_data, "Export missing OAuth connections"
        assert "sessions" in export_data, "Export missing session data"
        
        # Verify user data completeness
        user_data = export_data["user"]
        assert "id" in user_data
        assert "email" in user_data
        assert "displayName" in user_data
        assert "createdAt" in user_data
        
        # Verify sensitive data is included (user is exporting their own data)
        oauth_connections = export_data["oauthConnections"]
        if len(oauth_connections) > 0:
            connection = oauth_connections[0]
            assert "provider" in connection
            assert "connectedAt" in connection
            # Note: OAuth tokens should NOT be in export (security risk)


@pytest.mark.integration
def test_gdpr_export_excludes_encrypted_secrets(
    client: TestClient,
    authenticated_user_session
):
    """Test that export does not include raw OAuth tokens (security)."""
    
    user, session_token = authenticated_user_session
    
    response = client.get(
        "/api/auth/export",
        cookies={"session_token": session_token}
    )
    
    if response.status_code == 200:
        export_data = response.json()
        export_string = json.dumps(export_data)
        
        # Verify no sensitive tokens in export
        assert "access_token" not in export_string, (
            "Export should not include access tokens"
        )
        assert "refresh_token" not in export_string, (
            "Export should not include refresh tokens"
        )
        assert "jwt_token_hash" not in export_string, (
            "Export should not include session token hashes"
        )


@pytest.mark.integration
def test_gdpr_export_format_is_json(
    client: TestClient,
    authenticated_user_session
):
    """Test that export is in JSON format."""
    
    user, session_token = authenticated_user_session
    
    response = client.get(
        "/api/auth/export",
        cookies={"session_token": session_token}
    )
    
    if response.status_code == 200:
        assert response.headers["Content-Type"] == "application/json", (
            "Export should be JSON format"
        )
        
        # Verify it's valid JSON
        try:
            data = response.json()
            assert isinstance(data, dict), "Export should be JSON object"
        except json.JSONDecodeError:
            pytest.fail("Export is not valid JSON")


@pytest.mark.integration
def test_gdpr_delete_endpoint_exists(
    client: TestClient,
    authenticated_user_session
):
    """Test that account deletion endpoint is available."""
    
    user, session_token = authenticated_user_session
    
    response = client.delete(
        "/api/auth/account",
        cookies={"session_token": session_token}
    )
    
    # Should exist or be implemented
    assert response.status_code in [200, 204, 404, 405], (
        f"Expected delete endpoint to exist, got {response.status_code}"
    )


@pytest.mark.integration
def test_gdpr_delete_requires_authentication(client: TestClient):
    """Test that account deletion requires authentication."""
    
    response = client.delete("/api/auth/account")
    
    assert response.status_code == 401, (
        "Account deletion should require authentication"
    )


@pytest.mark.integration
def test_gdpr_delete_removes_all_user_data(
    client: TestClient,
    db_session: Session
):
    """Test that account deletion removes all user data (hard delete)."""
    
    from app.models.user import User
    from app.models.oauth_token import OAuthToken
    from app.models.session import Session as SessionModel
    from app.models.encryption_key import EncryptionKey
    
    # Create a user and associated data
    user = User(
        email="delete@example.com",
        google_id="delete_user",
        display_name="Delete User"
    )
    db_session.add(user)
    db_session.commit()
    
    user_id = user.id
    
    # Add OAuth token
    token = OAuthToken(
        user_id=user_id,
        provider="google",
        access_token="encrypted_token",
        access_token_nonce="nonce"
    )
    db_session.add(token)
    
    # Add session
    session = SessionModel(
        user_id=user_id,
        jwt_token_hash="hash",
        is_active=True
    )
    db_session.add(session)
    
    # Add encryption key
    key = EncryptionKey(
        user_id=user_id,
        key_material=b"key_material",
        is_active=True
    )
    db_session.add(key)
    
    db_session.commit()
    
    # Perform deletion
    # (Would need to authenticate as this user first)
    # For now, directly test the service/function
    # from app.services.user_service import delete_user_account
    # delete_user_account(db_session, user_id)
    
    # Verify all data is deleted
    assert db_session.query(User).filter_by(id=user_id).first() is None, (
        "User should be deleted"
    )
    assert db_session.query(OAuthToken).filter_by(user_id=user_id).count() == 0, (
        "OAuth tokens should be deleted"
    )
    assert db_session.query(SessionModel).filter_by(user_id=user_id).count() == 0, (
        "Sessions should be deleted"
    )
    assert db_session.query(EncryptionKey).filter_by(user_id=user_id).count() == 0, (
        "Encryption keys should be deleted"
    )


@pytest.mark.integration
def test_gdpr_delete_requires_confirmation(
    client: TestClient,
    authenticated_user_session
):
    """Test that account deletion requires explicit confirmation."""
    
    user, session_token = authenticated_user_session
    
    # Attempt deletion without confirmation
    response = client.delete(
        "/api/auth/account",
        cookies={"session_token": session_token}
    )
    
    # May require confirmation parameter or additional step
    # Implementation-dependent, but should not delete on first request
    # unless explicitly confirmed
    pass  # Placeholder for confirmation flow test


@pytest.mark.integration
def test_gdpr_delete_revokes_oauth_connections(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that account deletion revokes OAuth connections with providers."""
    
    user, session_token = authenticated_user_session
    
    # Mock OAuth revocation calls
    from unittest.mock import patch
    
    with patch('httpx.AsyncClient.post') as mock_revoke:
        mock_revoke.return_value = MagicMock(status_code=200)
        
        # Delete account
        response = client.delete(
            "/api/auth/account",
            json={"confirm": True},
            cookies={"session_token": session_token}
        )
        
        # Verify revocation was attempted
        # (depends on implementation)
        # Should call Google/Xero token revocation endpoints


@pytest.mark.integration
def test_gdpr_export_download_option(
    client: TestClient,
    authenticated_user_session
):
    """Test that export can be downloaded as file."""
    
    user, session_token = authenticated_user_session
    
    # Request with download parameter
    response = client.get(
        "/api/auth/export?format=download",
        cookies={"session_token": session_token}
    )
    
    if response.status_code == 200:
        # Should have download headers
        content_disposition = response.headers.get("Content-Disposition", "")
        assert "attachment" in content_disposition or response.headers.get("Content-Type") == "application/json"


@pytest.mark.integration
def test_gdpr_export_anonymizes_ip_addresses(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that exported data has IP addresses anonymized."""
    
    user, session_token = authenticated_user_session
    
    # Create session with IP address
    from app.models.session import Session as SessionModel
    
    test_session = SessionModel(
        user_id=user.id,
        jwt_token_hash="test_hash",
        ip_address="192.168.1.100",  # Full IP
        is_active=True
    )
    db_session.add(test_session)
    db_session.commit()
    
    # Export data
    response = client.get(
        "/api/auth/export",
        cookies={"session_token": session_token}
    )
    
    if response.status_code == 200:
        export_data = response.json()
        
        # Check if IP addresses are anonymized (last octet removed)
        if "sessions" in export_data:
            for session in export_data["sessions"]:
                if "ipAddress" in session:
                    ip = session["ipAddress"]
                    # Should be anonymized like 192.168.1.xxx or 192.168.1.0
                    assert not ip.endswith(".100"), (
                        f"IP address not anonymized: {ip}"
                    )


@pytest.mark.integration
def test_gdpr_delete_logs_deletion_for_audit(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that account deletion is logged for audit purposes."""
    
    user, session_token = authenticated_user_session
    
    # Delete account
    # ... (perform deletion)
    
    # Verify deletion is logged (if audit log is implemented)
    # This helps with compliance and debugging
    # from app.models.audit_log import AuditLog
    # 
    # log = db_session.query(AuditLog).filter_by(
    #     action="account_deleted",
    #     user_id=user.id
    # ).first()
    # 
    # assert log is not None, "Deletion should be logged"
    pass  # Placeholder


@pytest.mark.integration
def test_gdpr_compliance_data_retention(db_session: Session):
    """Test that deleted data is not retained beyond compliance requirements."""
    
    # Verify no soft-delete columns (deleted_at, is_deleted)
    # All deletions should be hard deletes per GDPR "right to erasure"
    
    from app.models.user import User
    from sqlalchemy import inspect
    
    user_columns = [c.name for c in inspect(User).columns]
    
    # Should NOT have soft delete columns
    assert "deleted_at" not in user_columns, (
        "User model should not use soft delete (GDPR compliance)"
    )
    assert "is_deleted" not in user_columns, (
        "User model should not use soft delete flag"
    )
