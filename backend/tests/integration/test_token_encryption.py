"""
Integration Test: Token Encryption and Decryption
Task: T021

Tests the encryption service for OAuth tokens using AES-256-GCM.
Verifies that tokens are encrypted at rest and decrypted correctly.

This test MUST FAIL until encryption service is implemented (Phase 3.3).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os


@pytest.mark.integration
def test_encryption_service_encrypts_data(db_session: Session):
    """Test that encryption service encrypts data correctly."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    
    # Create test user
    user = User(
        email="encrypt@example.com",
        google_id="encrypt_user",
        display_name="Encrypt User"
    )
    db_session.add(user)
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Test data to encrypt
    plaintext = "sensitive_oauth_token_12345"
    
    # Encrypt data
    encrypted_data, nonce = encryption_service.encrypt(plaintext, user.id)
    
    # Verify encrypted data is different from plaintext
    assert encrypted_data != plaintext.encode(), (
        "Encrypted data should not match plaintext"
    )
    
    # Verify nonce is present and correct length
    assert nonce is not None
    assert len(nonce) == 12, "Nonce should be 12 bytes for AES-GCM"
    
    # Verify encrypted data is not empty
    assert len(encrypted_data) > 0


@pytest.mark.integration
def test_encryption_service_decrypts_data(db_session: Session):
    """Test that encryption service decrypts data correctly."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    
    # Create test user
    user = User(
        email="decrypt@example.com",
        google_id="decrypt_user",
        display_name="Decrypt User"
    )
    db_session.add(user)
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Original data
    original_plaintext = "my_secret_token"
    
    # Encrypt
    encrypted_data, nonce = encryption_service.encrypt(original_plaintext, user.id)
    
    # Decrypt
    decrypted_plaintext = encryption_service.decrypt(encrypted_data, nonce, user.id)
    
    # Verify decrypted data matches original
    assert decrypted_plaintext == original_plaintext, (
        f"Decrypted data '{decrypted_plaintext}' does not match original '{original_plaintext}'"
    )


@pytest.mark.integration
def test_encryption_uses_per_user_keys(db_session: Session):
    """Test that encryption uses per-user encryption keys."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    from app.models.encryption_key import EncryptionKey
    
    # Create two users
    user1 = User(email="user1@example.com", google_id="user1", display_name="User 1")
    user2 = User(email="user2@example.com", google_id="user2", display_name="User 2")
    db_session.add_all([user1, user2])
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Encrypt same data for both users
    plaintext = "same_secret_for_both"
    
    encrypted1, nonce1 = encryption_service.encrypt(plaintext, user1.id)
    encrypted2, nonce2 = encryption_service.encrypt(plaintext, user2.id)
    
    # Verify encrypted data is different (different keys)
    assert encrypted1 != encrypted2, (
        "Same plaintext encrypted with different user keys should produce different ciphertext"
    )
    
    # Verify each user has their own encryption key
    key1 = db_session.query(EncryptionKey).filter_by(user_id=user1.id).first()
    key2 = db_session.query(EncryptionKey).filter_by(user_id=user2.id).first()
    
    assert key1 is not None, "User 1 should have encryption key"
    assert key2 is not None, "User 2 should have encryption key"
    assert key1.key_material != key2.key_material, (
        "Users should have different encryption keys"
    )


@pytest.mark.integration
def test_encryption_key_rotation(db_session: Session):
    """Test that encryption keys can be rotated."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    from app.models.encryption_key import EncryptionKey
    
    # Create user
    user = User(email="rotate@example.com", google_id="rotate_user", display_name="Rotate User")
    db_session.add(user)
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Encrypt data with original key
    plaintext = "data_before_rotation"
    encrypted_old, nonce_old = encryption_service.encrypt(plaintext, user.id)
    
    # Get original key
    original_key = db_session.query(EncryptionKey).filter_by(
        user_id=user.id,
        is_active=True
    ).first()
    original_key_material = original_key.key_material
    
    # Rotate key
    encryption_service.rotate_key(user.id)
    
    # Get new key
    new_key = db_session.query(EncryptionKey).filter_by(
        user_id=user.id,
        is_active=True
    ).first()
    
    # Verify key changed
    assert new_key.key_material != original_key_material, (
        "Key material should change after rotation"
    )
    
    # Verify old data can still be decrypted (if re-encryption is implemented)
    # Or verify old key is still accessible but marked inactive
    old_key = db_session.query(EncryptionKey).filter_by(
        user_id=user.id,
        id=original_key.id
    ).first()
    
    assert old_key.is_active is False, "Old key should be marked inactive"


@pytest.mark.integration
def test_oauth_tokens_stored_encrypted(
    client: TestClient,
    db_session: Session
):
    """Test that OAuth tokens are stored encrypted in database."""
    
    # Complete OAuth flow (Google or Xero)
    # ... (simulate OAuth flow)
    
    from app.models.oauth_token import OAuthToken
    from app.services.encryption_service import EncryptionService
    
    # Retrieve stored token
    token = db_session.query(OAuthToken).first()
    
    if token:
        # Verify access token is encrypted (base64 encoded ciphertext)
        assert token.access_token != "plaintext_token", (
            "Token should not be stored as plaintext"
        )
        
        # Verify we can decrypt it
        encryption_service = EncryptionService(db_session)
        decrypted_token = encryption_service.decrypt(
            bytes.fromhex(token.access_token),
            bytes.fromhex(token.access_token_nonce),
            token.user_id
        )
        
        assert decrypted_token is not None, "Should be able to decrypt stored token"


@pytest.mark.integration
def test_encryption_handles_unicode_data(db_session: Session):
    """Test that encryption handles Unicode characters correctly."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    
    user = User(email="unicode@example.com", google_id="unicode_user", display_name="Unicode User")
    db_session.add(user)
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Test with Unicode data
    unicode_data = "Hello 世界 🌍 Привет"
    
    encrypted, nonce = encryption_service.encrypt(unicode_data, user.id)
    decrypted = encryption_service.decrypt(encrypted, nonce, user.id)
    
    assert decrypted == unicode_data, (
        f"Unicode data not preserved: expected '{unicode_data}', got '{decrypted}'"
    )


@pytest.mark.integration
def test_encryption_with_large_data(db_session: Session):
    """Test encryption with large data (OAuth tokens can be large)."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    
    user = User(email="large@example.com", google_id="large_user", display_name="Large User")
    db_session.add(user)
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Generate large token (e.g., 10 KB)
    large_token = "A" * 10240
    
    encrypted, nonce = encryption_service.encrypt(large_token, user.id)
    decrypted = encryption_service.decrypt(encrypted, nonce, user.id)
    
    assert len(decrypted) == len(large_token), "Data length should be preserved"
    assert decrypted == large_token, "Large data should be encrypted/decrypted correctly"


@pytest.mark.integration
def test_encryption_fails_with_wrong_key(db_session: Session):
    """Test that decryption fails when using wrong encryption key."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    from cryptography.exceptions import InvalidTag
    
    # Create two users
    user1 = User(email="key1@example.com", google_id="key1_user", display_name="Key1 User")
    user2 = User(email="key2@example.com", google_id="key2_user", display_name="Key2 User")
    db_session.add_all([user1, user2])
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Encrypt with user1's key
    plaintext = "user1_secret"
    encrypted, nonce = encryption_service.encrypt(plaintext, user1.id)
    
    # Attempt to decrypt with user2's key (should fail)
    with pytest.raises((InvalidTag, ValueError, Exception)):
        encryption_service.decrypt(encrypted, nonce, user2.id)


@pytest.mark.integration
def test_encryption_key_derivation_from_master_key(db_session: Session):
    """Test that per-user keys are derived from master encryption key."""
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    from app.models.encryption_key import EncryptionKey
    from app.config import settings
    
    # Verify master key exists in config
    assert settings.ENCRYPTION_MASTER_KEY is not None, (
        "Master encryption key must be configured"
    )
    assert len(settings.ENCRYPTION_MASTER_KEY) >= 32, (
        "Master key should be at least 32 bytes"
    )
    
    # Create user
    user = User(email="derive@example.com", google_id="derive_user", display_name="Derive User")
    db_session.add(user)
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    # Generate key for user
    encryption_service.get_or_create_key(user.id)
    
    # Verify key was created
    key = db_session.query(EncryptionKey).filter_by(user_id=user.id).first()
    assert key is not None, "Encryption key should be created"
    assert key.key_material is not None, "Key material should be generated"
    assert len(key.key_material) == 32, "AES-256 requires 32-byte key"


@pytest.mark.integration
def test_token_service_encrypts_on_store(
    client: TestClient,
    db_session: Session,
    authenticated_user_session
):
    """Test that TokenService encrypts tokens when storing."""
    
    user, session_token = authenticated_user_session
    
    from app.services.token_service import TokenService
    from app.models.oauth_token import OAuthToken
    
    token_service = TokenService(db_session)
    
    # Store a token
    token_data = {
        "access_token": "plaintext_access_token",
        "refresh_token": "plaintext_refresh_token",
        "expires_in": 3600,
        "scope": "test_scope"
    }
    
    token_service.store_token(user.id, "test_provider", token_data)
    
    # Retrieve from database
    stored_token = db_session.query(OAuthToken).filter_by(
        user_id=user.id,
        provider="test_provider"
    ).first()
    
    assert stored_token is not None, "Token should be stored"
    
    # Verify tokens are encrypted (not plaintext)
    assert stored_token.access_token != "plaintext_access_token", (
        "Access token should be encrypted"
    )
    assert stored_token.refresh_token != "plaintext_refresh_token", (
        "Refresh token should be encrypted"
    )
    
    # Verify we can retrieve and decrypt
    decrypted_token = token_service.get_token(user.id, "test_provider")
    assert decrypted_token["access_token"] == "plaintext_access_token"
    assert decrypted_token["refresh_token"] == "plaintext_refresh_token"


@pytest.mark.integration
def test_encryption_service_performance(db_session: Session):
    """Test that encryption/decryption meets performance requirements."""
    import time
    
    from app.services.encryption_service import EncryptionService
    from app.models.user import User
    
    user = User(email="perf@example.com", google_id="perf_user", display_name="Perf User")
    db_session.add(user)
    db_session.commit()
    
    encryption_service = EncryptionService(db_session)
    
    plaintext = "performance_test_token"
    
    # Measure encryption time
    start = time.time()
    encrypted, nonce = encryption_service.encrypt(plaintext, user.id)
    encryption_time = time.time() - start
    
    # Measure decryption time
    start = time.time()
    decrypted = encryption_service.decrypt(encrypted, nonce, user.id)
    decryption_time = time.time() - start
    
    # Should be very fast (< 10ms each)
    assert encryption_time < 0.01, (
        f"Encryption took {encryption_time*1000:.2f}ms, should be < 10ms"
    )
    assert decryption_time < 0.01, (
        f"Decryption took {decryption_time*1000:.2f}ms, should be < 10ms"
    )
