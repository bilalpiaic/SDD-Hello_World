"""Encryption service for AES-256-GCM token encryption."""

import os
from typing import Tuple
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from base64 import b64encode, b64decode


class EncryptionService:
    """Service for encrypting and decrypting sensitive data using AES-256-GCM."""
    
    def __init__(self, master_key: str):
        """
        Initialize encryption service with application master key.
        
        Args:
            master_key: Application master key from environment variable
        """
        if not master_key or len(master_key) < 32:
            raise ValueError("Master key must be at least 32 characters")
        self.master_key = master_key.encode()
    
    def generate_user_key(self) -> Tuple[bytes, bytes]:
        """
        Generate a new encryption key and salt for a user.
        
        Returns:
            Tuple of (encrypted_key, salt)
        """
        # Generate random 32-byte key for user
        user_key = AESGCM.generate_key(bit_length=256)
        
        # Generate random salt
        salt = os.urandom(16)
        
        # Encrypt user key with master key
        encrypted_key = self._encrypt_with_master_key(user_key, salt)
        
        return encrypted_key, salt
    
    def _encrypt_with_master_key(self, data: bytes, salt: bytes) -> bytes:
        """
        Encrypt data with master key using PBKDF2 key derivation.
        
        Args:
            data: Data to encrypt
            salt: Salt for key derivation
            
        Returns:
            Encrypted data with nonce prepended
        """
        # Derive key from master key using PBKDF2
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        derived_key = kdf.derive(self.master_key)
        
        # Encrypt with AES-256-GCM
        aesgcm = AESGCM(derived_key)
        nonce = os.urandom(12)  # 96-bit nonce for GCM
        ciphertext = aesgcm.encrypt(nonce, data, None)
        
        # Prepend nonce to ciphertext
        return nonce + ciphertext
    
    def _decrypt_with_master_key(self, encrypted_data: bytes, salt: bytes) -> bytes:
        """
        Decrypt data with master key using PBKDF2 key derivation.
        
        Args:
            encrypted_data: Encrypted data with nonce prepended
            salt: Salt used for key derivation
            
        Returns:
            Decrypted data
        """
        # Derive key from master key using PBKDF2
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        derived_key = kdf.derive(self.master_key)
        
        # Extract nonce and ciphertext
        nonce = encrypted_data[:12]
        ciphertext = encrypted_data[12:]
        
        # Decrypt with AES-256-GCM
        aesgcm = AESGCM(derived_key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        
        return plaintext
    
    def encrypt_token(self, token: str, user_key_encrypted: bytes, salt: bytes) -> bytes:
        """
        Encrypt a token using the user's encryption key.
        
        Args:
            token: Token string to encrypt
            user_key_encrypted: User's encrypted encryption key
            salt: Salt used for user key encryption
            
        Returns:
            Encrypted token with nonce prepended
        """
        # Decrypt user's encryption key
        user_key = self._decrypt_with_master_key(user_key_encrypted, salt)
        
        # Encrypt token with user key
        aesgcm = AESGCM(user_key)
        nonce = os.urandom(12)
        token_bytes = token.encode('utf-8')
        ciphertext = aesgcm.encrypt(nonce, token_bytes, None)
        
        # Prepend nonce to ciphertext
        return nonce + ciphertext
    
    def decrypt_token(self, encrypted_token: bytes, user_key_encrypted: bytes, salt: bytes) -> str:
        """
        Decrypt a token using the user's encryption key.
        
        Args:
            encrypted_token: Encrypted token with nonce prepended
            user_key_encrypted: User's encrypted encryption key
            salt: Salt used for user key encryption
            
        Returns:
            Decrypted token string
        """
        # Decrypt user's encryption key
        user_key = self._decrypt_with_master_key(user_key_encrypted, salt)
        
        # Extract nonce and ciphertext
        nonce = encrypted_token[:12]
        ciphertext = encrypted_token[12:]
        
        # Decrypt token with user key
        aesgcm = AESGCM(user_key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        
        return plaintext.decode('utf-8')
    
    def rotate_user_key(self, old_key_encrypted: bytes, old_salt: bytes) -> Tuple[bytes, bytes]:
        """
        Rotate a user's encryption key.
        
        Args:
            old_key_encrypted: Current encrypted user key
            old_salt: Current salt
            
        Returns:
            Tuple of (new_encrypted_key, new_salt)
        """
        # Generate new key and salt
        new_encrypted_key, new_salt = self.generate_user_key()
        
        return new_encrypted_key, new_salt


# Global instance (initialized in app startup)
_encryption_service: EncryptionService = None


def get_encryption_service() -> EncryptionService:
    """Get the global encryption service instance."""
    if _encryption_service is None:
        raise RuntimeError("Encryption service not initialized. Call init_encryption_service() first.")
    return _encryption_service


def init_encryption_service(master_key: str):
    """
    Initialize the global encryption service.
    
    Args:
        master_key: Application master key from environment variable
    """
    global _encryption_service
    _encryption_service = EncryptionService(master_key)
