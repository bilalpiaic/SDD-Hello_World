# Data Model: OAuth Authentication & Credentials Management

**Feature**: 001-oauth-authentication  
**Date**: 2025-01-10  
**Database**: PostgreSQL 16+  
**ORM**: SQLAlchemy 2.0+

---

## Overview

This document defines the complete database schema for the OAuth authentication system. All tables use UUIDs as primary keys for security and distributed system compatibility. Sensitive data (OAuth tokens) are encrypted at rest using AES-256-GCM.

---

## Entity Relationship Diagram

```
┌─────────────────────┐
│      users          │
│  PK: id (UUID)      │
│  UK: email          │
│  UK: google_id      │
└──────────┬──────────┘
           │
           │ 1:N
           │
     ┌─────┴─────┬──────────────┬────────────────┐
     │           │              │                │
     ▼           ▼              ▼                ▼
┌────────┐  ┌─────────┐  ┌──────────┐  ┌─────────────────┐
│oauth_  │  │sessions │  │encryption│  │audit_logs       │
│tokens  │  │         │  │_keys     │  │(future)         │
└────────┘  └─────────┘  └──────────┘  └─────────────────┘
```

---

## Table: users

Stores user account information from Google OAuth.

### Schema

```sql
CREATE TABLE users (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Google OAuth Data
    email VARCHAR(255) UNIQUE NOT NULL,
    google_id VARCHAR(255) UNIQUE NOT NULL,
    display_name VARCHAR(255),
    avatar_url TEXT,
    
    -- Account Status
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    
    -- GDPR Compliance
    gdpr_consent_at TIMESTAMP WITH TIME ZONE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    last_login_at TIMESTAMP WITH TIME ZONE,
    
    -- Constraints
    CONSTRAINT users_email_valid CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

-- Indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_google_id ON users(google_id);
CREATE INDEX idx_users_created_at ON users(created_at DESC);
CREATE INDEX idx_users_last_login_at ON users(last_login_at DESC);

-- Trigger for updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();
```

### SQLAlchemy Model

```python
from sqlalchemy import Column, String, Boolean, DateTime, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

class User(Base):
    __tablename__ = 'users'
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Google OAuth Data
    email = Column(String(255), unique=True, nullable=False, index=True)
    google_id = Column(String(255), unique=True, nullable=False, index=True)
    display_name = Column(String(255))
    avatar_url = Column(Text)
    
    # Account Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # GDPR Compliance
    gdpr_consent_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_login_at = Column(DateTime(timezone=True))
    
    # Relationships
    oauth_tokens = relationship('OAuthToken', back_populates='user', cascade='all, delete-orphan')
    sessions = relationship('Session', back_populates='user', cascade='all, delete-orphan')
    encryption_key = relationship('EncryptionKey', back_populates='user', uselist=False, cascade='all, delete-orphan')
    
    # Indexes
    __table_args__ = (
        Index('idx_users_created_at', created_at.desc()),
        Index('idx_users_last_login_at', last_login_at.desc()),
    )
```

### Field Descriptions

| Field | Type | Description | Required | Default |
|-------|------|-------------|----------|---------|
| id | UUID | Unique user identifier | Yes | Auto-generated |
| email | VARCHAR(255) | User's email from Google | Yes | - |
| google_id | VARCHAR(255) | Google's unique user ID | Yes | - |
| display_name | VARCHAR(255) | User's full name | No | NULL |
| avatar_url | TEXT | URL to user's profile picture | No | NULL |
| is_active | BOOLEAN | Account active status | Yes | TRUE |
| gdpr_consent_at | TIMESTAMP | When user consented to data processing | No | NULL |
| created_at | TIMESTAMP | Account creation timestamp | Yes | NOW() |
| updated_at | TIMESTAMP | Last update timestamp | Yes | NOW() |
| last_login_at | TIMESTAMP | Last successful login | No | NULL |

### Business Rules

1. **Email Validation**: Must be valid email format (enforced by CHECK constraint)
2. **Unique Constraint**: Email and google_id must be unique
3. **Soft Delete**: Set `is_active = FALSE` instead of deleting (for audit)
4. **GDPR Consent**: Required before storing any additional data
5. **Auto Timestamps**: created_at and updated_at managed automatically

---

## Table: oauth_tokens

Stores encrypted OAuth access and refresh tokens for Google and Xero.

### Schema

```sql
CREATE TABLE oauth_tokens (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign Key
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Provider Information
    provider VARCHAR(50) NOT NULL, -- 'google' or 'xero'
    
    -- Encrypted Tokens (AES-256-GCM)
    access_token_encrypted BYTEA NOT NULL,
    refresh_token_encrypted BYTEA,
    
    -- Token Metadata
    token_type VARCHAR(50), -- 'Bearer'
    expires_at TIMESTAMP WITH TIME ZONE,
    scope TEXT[], -- Array of granted scopes
    
    -- Xero-Specific Fields
    xero_tenant_id VARCHAR(255), -- Xero organization ID
    xero_tenant_name VARCHAR(255), -- Xero organization name
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    last_refreshed_at TIMESTAMP WITH TIME ZONE,
    
    -- Constraints
    UNIQUE(user_id, provider, xero_tenant_id)
);

-- Indexes
CREATE INDEX idx_oauth_tokens_user_provider ON oauth_tokens(user_id, provider);
CREATE INDEX idx_oauth_tokens_expires_at ON oauth_tokens(expires_at);
CREATE INDEX idx_oauth_tokens_xero_tenant ON oauth_tokens(xero_tenant_id) WHERE xero_tenant_id IS NOT NULL;

-- Trigger for updated_at
CREATE TRIGGER oauth_tokens_updated_at
BEFORE UPDATE ON oauth_tokens
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();
```

### SQLAlchemy Model

```python
from sqlalchemy import Column, String, LargeBinary, DateTime, ARRAY, ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

class OAuthToken(Base):
    __tablename__ = 'oauth_tokens'
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign Key
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    # Provider Information
    provider = Column(String(50), nullable=False)  # 'google' or 'xero'
    
    # Encrypted Tokens
    access_token_encrypted = Column(LargeBinary, nullable=False)
    refresh_token_encrypted = Column(LargeBinary)
    
    # Token Metadata
    token_type = Column(String(50))
    expires_at = Column(DateTime(timezone=True))
    scope = Column(ARRAY(String))
    
    # Xero-Specific
    xero_tenant_id = Column(String(255))
    xero_tenant_name = Column(String(255))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_refreshed_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship('User', back_populates='oauth_tokens')
    
    # Constraints and Indexes
    __table_args__ = (
        UniqueConstraint('user_id', 'provider', 'xero_tenant_id', name='uq_user_provider_tenant'),
        Index('idx_oauth_tokens_user_provider', 'user_id', 'provider'),
        Index('idx_oauth_tokens_expires_at', 'expires_at'),
    )
```

### Field Descriptions

| Field | Type | Description | Required | Encrypted |
|-------|------|-------------|----------|-----------|
| id | UUID | Unique token record ID | Yes | No |
| user_id | UUID | Reference to users table | Yes | No |
| provider | VARCHAR(50) | OAuth provider ('google', 'xero') | Yes | No |
| access_token_encrypted | BYTEA | Encrypted OAuth access token | Yes | Yes (AES-256-GCM) |
| refresh_token_encrypted | BYTEA | Encrypted OAuth refresh token | No | Yes (AES-256-GCM) |
| token_type | VARCHAR(50) | Token type (typically 'Bearer') | No | No |
| expires_at | TIMESTAMP | Access token expiration time | No | No |
| scope | TEXT[] | Array of OAuth scopes granted | No | No |
| xero_tenant_id | VARCHAR(255) | Xero organization ID | No | No |
| xero_tenant_name | VARCHAR(255) | Xero organization name | No | No |
| created_at | TIMESTAMP | Token creation timestamp | Yes | No |
| updated_at | TIMESTAMP | Last update timestamp | Yes | No |
| last_refreshed_at | TIMESTAMP | Last token refresh timestamp | No | No |

### Business Rules

1. **Encryption**: All tokens encrypted using AES-256-GCM before storage
2. **Unique Constraint**: One token per user/provider/tenant combination
3. **Cascade Delete**: Delete tokens when user is deleted
4. **Token Refresh**: Update `last_refreshed_at` when refresh_token used
5. **Expiration**: Check `expires_at` before using access_token
6. **Multi-Org Xero**: Multiple Xero tokens per user (different tenant_ids)

### Encryption Format

```
access_token_encrypted structure:
[12 bytes: nonce][N bytes: ciphertext][16 bytes: authentication tag]

Total: 12 + len(plaintext) + 16 bytes
```

---

## Table: sessions

Stores active user sessions with JWT token references.

### Schema

```sql
CREATE TABLE sessions (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign Key
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Session Tokens
    token VARCHAR(255) UNIQUE NOT NULL, -- JWT token hash (SHA-256)
    csrf_token VARCHAR(255) UNIQUE NOT NULL, -- CSRF protection token
    
    -- Session Metadata
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    last_activity_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Client Information
    ip_address INET,
    user_agent TEXT,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Constraints
    CHECK (expires_at > created_at)
);

-- Indexes
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_token ON sessions(token);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);
CREATE INDEX idx_sessions_last_activity ON sessions(last_activity_at DESC);

-- Automatic cleanup of expired sessions (optional cron job)
CREATE OR REPLACE FUNCTION cleanup_expired_sessions()
RETURNS void AS $$
BEGIN
    DELETE FROM sessions WHERE expires_at < NOW();
END;
$$ LANGUAGE plpgsql;
```

### SQLAlchemy Model

```python
from sqlalchemy import Column, String, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.orm import relationship
import uuid

class Session(Base):
    __tablename__ = 'sessions'
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign Key
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    # Session Tokens
    token = Column(String(255), unique=True, nullable=False, index=True)
    csrf_token = Column(String(255), unique=True, nullable=False)
    
    # Session Metadata
    expires_at = Column(DateTime(timezone=True), nullable=False)
    last_activity_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Client Information
    ip_address = Column(INET)
    user_agent = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship('User', back_populates='sessions')
    
    # Constraints and Indexes
    __table_args__ = (
        CheckConstraint('expires_at > created_at', name='check_expires_after_created'),
        Index('idx_sessions_user_id', 'user_id'),
        Index('idx_sessions_expires_at', 'expires_at'),
        Index('idx_sessions_last_activity', last_activity_at.desc()),
    )
```

### Field Descriptions

| Field | Type | Description | Required | Indexed |
|-------|------|-------------|----------|---------|
| id | UUID | Unique session identifier | Yes | Primary |
| user_id | UUID | Reference to users table | Yes | Yes |
| token | VARCHAR(255) | SHA-256 hash of JWT token | Yes | Unique |
| csrf_token | VARCHAR(255) | CSRF protection token | Yes | Unique |
| expires_at | TIMESTAMP | Session expiration time | Yes | Yes |
| last_activity_at | TIMESTAMP | Last activity timestamp | Yes | Yes |
| ip_address | INET | Client IP address | No | No |
| user_agent | TEXT | Client user agent string | No | No |
| created_at | TIMESTAMP | Session creation time | Yes | No |

### Business Rules

1. **Token Storage**: Store SHA-256 hash of JWT (not plaintext)
2. **Expiration**: Automatically expire after 30 minutes of inactivity
3. **Activity Tracking**: Update `last_activity_at` on each request
4. **CSRF Protection**: Validate csrf_token on state-changing operations
5. **Cleanup**: Periodically delete expired sessions (daily cron job)
6. **Single Sign-On**: Multiple sessions allowed per user (different devices)

### Session Lifecycle

```
1. Login → Create session with 30-minute expiration
2. Each Request → Update last_activity_at, extend expiration
3. 30 Minutes Inactive → Session expires
4. Logout → Delete session immediately
5. Daily Cleanup → Remove expired sessions from database
```

---

## Table: encryption_keys

Stores per-user encryption keys for token encryption.

### Schema

```sql
CREATE TABLE encryption_keys (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign Key (one key per user)
    user_id UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Encrypted Key (encrypted with master key from environment)
    key_encrypted BYTEA NOT NULL,
    salt BYTEA NOT NULL, -- For key derivation (32 bytes)
    
    -- Key Rotation
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    rotated_at TIMESTAMP WITH TIME ZONE,
    
    -- Constraints
    CHECK (LENGTH(salt) = 32)
);

-- Index
CREATE INDEX idx_encryption_keys_user_id ON encryption_keys(user_id);
```

### SQLAlchemy Model

```python
from sqlalchemy import Column, LargeBinary, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

class EncryptionKey(Base):
    __tablename__ = 'encryption_keys'
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign Key (one-to-one with user)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    
    # Encrypted Key
    key_encrypted = Column(LargeBinary, nullable=False)
    salt = Column(LargeBinary, nullable=False)
    
    # Key Rotation
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    rotated_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship('User', back_populates='encryption_key')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('LENGTH(salt) = 32', name='check_salt_length'),
    )
```

### Field Descriptions

| Field | Type | Description | Required | Purpose |
|-------|------|-------------|----------|---------|
| id | UUID | Unique key record ID | Yes | Primary key |
| user_id | UUID | Reference to users table (unique) | Yes | One key per user |
| key_encrypted | BYTEA | User's encryption key (encrypted) | Yes | Encrypt OAuth tokens |
| salt | BYTEA | 32-byte salt for key derivation | Yes | PBKDF2 key derivation |
| created_at | TIMESTAMP | Key creation timestamp | Yes | Audit trail |
| rotated_at | TIMESTAMP | Key rotation timestamp | No | Security rotation |

### Business Rules

1. **One Key Per User**: Unique constraint on user_id
2. **Master Key**: Stored in environment variable (AWS Secrets Manager in production)
3. **Key Derivation**: PBKDF2-SHA256 with 600,000 iterations
4. **Salt Generation**: Cryptographically secure random 32 bytes
5. **Key Rotation**: Support for rotating keys without data loss
6. **Cascade Delete**: Delete key when user is deleted

### Key Derivation Process

```python
# Pseudocode for key derivation
master_key = os.getenv('ENCRYPTION_MASTER_KEY')  # 32 bytes
user_salt = os.urandom(32)  # Generate random salt

# Derive user key from master key + salt
kdf = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=32,
    salt=user_salt,
    iterations=600000  # OWASP recommendation
)
user_key = kdf.derive(master_key)

# Encrypt user key for storage
encrypted_user_key = encrypt_with_master_key(user_key, master_key)

# Store encrypted_user_key and user_salt in database
```

---

## Data Retention & GDPR

### Retention Periods

| Data Type | Active User | Inactive User | Deleted User |
|-----------|-------------|---------------|--------------|
| User profile | Indefinite | 180 days | 30 days |
| OAuth tokens | Indefinite | Revoked immediately | Revoked immediately |
| Sessions | 7 days max | Expired immediately | Deleted immediately |
| Encryption keys | Indefinite | 180 days | Deleted immediately |
| Audit logs | 90 days | 90 days | Anonymized, 90 days |

### GDPR Right to Erasure

When user requests account deletion:
1. Revoke OAuth tokens at providers (Google, Xero)
2. Delete all sessions immediately
3. Delete encryption keys immediately
4. Anonymize audit logs (replace user_id with hash)
5. Mark user as deleted (soft delete) for 30 days
6. Hard delete user after 30 days (compliance grace period)

### Data Export Format

```json
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "display_name": "John Doe",
    "created_at": "2025-01-10T00:00:00Z",
    "last_login_at": "2025-01-10T12:00:00Z"
  },
  "oauth_connections": [
    {
      "provider": "google",
      "scopes": ["openid", "profile", "email"],
      "connected_at": "2025-01-10T00:00:00Z"
    },
    {
      "provider": "xero",
      "tenant_name": "My Business",
      "scopes": ["accounting.transactions", "accounting.contacts"],
      "connected_at": "2025-01-10T01:00:00Z"
    }
  ],
  "active_sessions": [
    {
      "created_at": "2025-01-10T12:00:00Z",
      "last_activity": "2025-01-10T12:30:00Z",
      "ip_address": "192.168.1.1",
      "user_agent": "Mozilla/5.0..."
    }
  ]
}
```

---

## Migration Scripts

### Initial Migration (001_initial_schema.py)

```python
"""Initial OAuth authentication schema

Revision ID: 001
Revises: 
Create Date: 2025-01-10
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('google_id', sa.String(255), nullable=False, unique=True),
        sa.Column('display_name', sa.String(255)),
        sa.Column('avatar_url', sa.Text()),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('gdpr_consent_at', sa.DateTime(timezone=True)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('last_login_at', sa.DateTime(timezone=True))
    )
    
    # Create indexes for users
    op.create_index('idx_users_email', 'users', ['email'])
    op.create_index('idx_users_google_id', 'users', ['google_id'])
    
    # Create oauth_tokens table
    op.create_table(
        'oauth_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        sa.Column('access_token_encrypted', sa.LargeBinary(), nullable=False),
        sa.Column('refresh_token_encrypted', sa.LargeBinary()),
        sa.Column('token_type', sa.String(50)),
        sa.Column('expires_at', sa.DateTime(timezone=True)),
        sa.Column('scope', postgresql.ARRAY(sa.String())),
        sa.Column('xero_tenant_id', sa.String(255)),
        sa.Column('xero_tenant_name', sa.String(255)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('last_refreshed_at', sa.DateTime(timezone=True)),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    
    # Create unique constraint for oauth_tokens
    op.create_index(
        'uq_user_provider_tenant',
        'oauth_tokens',
        ['user_id', 'provider', 'xero_tenant_id'],
        unique=True
    )
    
    # Create sessions table
    op.create_table(
        'sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('token', sa.String(255), nullable=False, unique=True),
        sa.Column('csrf_token', sa.String(255), nullable=False, unique=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_activity_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('ip_address', postgresql.INET()),
        sa.Column('user_agent', sa.Text()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    
    # Create indexes for sessions
    op.create_index('idx_sessions_user_id', 'sessions', ['user_id'])
    op.create_index('idx_sessions_token', 'sessions', ['token'])
    op.create_index('idx_sessions_expires_at', 'sessions', ['expires_at'])
    
    # Create encryption_keys table
    op.create_table(
        'encryption_keys',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False, unique=True),
        sa.Column('key_encrypted', sa.LargeBinary(), nullable=False),
        sa.Column('salt', sa.LargeBinary(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('rotated_at', sa.DateTime(timezone=True)),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )

def downgrade():
    op.drop_table('encryption_keys')
    op.drop_table('sessions')
    op.drop_table('oauth_tokens')
    op.drop_table('users')
```

---

## Summary

**Total Tables**: 4  
**Total Relationships**: 3 (1:N, 1:N, 1:1)  
**Encrypted Fields**: 3 (access_token, refresh_token, encryption_key)  
**Unique Constraints**: 5  
**Indexes**: 12  
**Foreign Keys**: 4 (all with CASCADE delete)

**Security Features**:
- AES-256-GCM encryption for tokens
- SHA-256 hash for session tokens
- Per-user encryption keys
- CSRF protection tokens
- IP and user agent tracking

**GDPR Compliance**:
- Right to access (data export)
- Right to erasure (account deletion)
- Data retention policies
- Consent tracking

**Performance Optimizations**:
- Strategic indexes on frequently queried fields
- Automatic session cleanup
- Efficient foreign key constraints
