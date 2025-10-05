# Research: OAuth Authentication & Credentials Management

**Feature**: 001-oauth-authentication  
**Date**: 2025-01-10  
**Phase**: 0 (Outline & Research)

## Research Objectives

1. Select optimal OAuth 2.0 libraries for frontend and backend
2. Determine token encryption approach
3. Define session management strategy
4. Establish OAuth flow patterns for Google and Xero
5. Research GDPR compliance requirements for authentication

---

## 1. OAuth Library Selection

### Frontend (Next.js)

**Decision**: NextAuth.js v5 (Auth.js)

**Rationale**:
- Industry-standard OAuth library for Next.js
- Built-in support for Google OAuth provider
- Server Components compatible (Next.js 15+)
- Handles CSRF, session management, token rotation
- Extensible for custom providers (Xero)
- Type-safe with TypeScript
- Active maintenance and large community

**Alternatives Considered**:
- Custom OAuth implementation: Rejected (security risk, reinventing wheel)
- Passport.js: Rejected (Express-focused, less Next.js integration)
- Lucia: Considered but NextAuth.js more mature

**Implementation Notes**:
- Configure Google provider with OpenID Connect
- Create custom Xero provider using OAuth 2.0 specification
- Use database adapter for session persistence

### Backend (FastAPI)

**Decision**: Authlib v1.3+

**Rationale**:
- Comprehensive OAuth 2.0/OpenID Connect client library
- Python standard for OAuth flows
- Async support (FastAPI compatible)
- Handles token refresh, expiration, validation
- Secure by default
- Well-documented

**Alternatives Considered**:
- OAuthLib: Rejected (lower-level, more complex)
- Custom OAuth: Rejected (security risk, maintenance burden)
- HTTPX OAuth: Considered but Authlib more feature-complete

**Implementation Notes**:
- Use `AsyncOAuth2Client` for async operations
- Configure separate clients for Google and Xero
- Handle PKCE flow for additional security

---

## 2. Token Encryption Approach

### Decision: AES-256-GCM with Per-User Encryption Keys

**Rationale**:
- AES-256-GCM provides authenticated encryption (confidentiality + integrity)
- FIPS 140-2 compliant
- Per-user keys limit blast radius if master key compromised
- Galois/Counter Mode (GCM) provides authentication without separate HMAC
- Industry standard for at-rest encryption

**Architecture**:
1. **Master Key**: Stored in environment variable (never in database)
2. **User Keys**: Derived from master key + user salt, encrypted and stored per user
3. **Token Encryption**: OAuth tokens encrypted with user key
4. **Key Rotation**: Support for key rotation without data loss

**Implementation Details**:
```python
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Derive user key from master key + user salt
def derive_user_key(master_key: bytes, user_salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=user_salt,
        iterations=600000  # OWASP recommendation
    )
    return kdf.derive(master_key)

# Encrypt token with AESGCM
def encrypt_token(token: str, user_key: bytes) -> bytes:
    aesgcm = AESGCM(user_key)
    nonce = os.urandom(12)  # 96-bit nonce
    ciphertext = aesgcm.encrypt(nonce, token.encode(), None)
    return nonce + ciphertext  # Prepend nonce to ciphertext

# Decrypt token
def decrypt_token(encrypted: bytes, user_key: bytes) -> str:
    aesgcm = AESGCM(user_key)
    nonce, ciphertext = encrypted[:12], encrypted[12:]
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode()
```

**Alternatives Considered**:
- AES-CBC: Rejected (requires separate authentication via HMAC)
- RSA encryption: Rejected (slower, overkill for symmetric keys)
- Database-level encryption only: Rejected (less granular control)
- Fernet: Considered (simpler) but AES-GCM is more standard

**Security Notes**:
- Master key stored in environment variable (AWS Secrets Manager in production)
- User salts randomly generated (cryptographically secure)
- Nonces never reused (random generation per encryption)
- Failed decryption logged as security event

---

## 3. Session Management Strategy

### Decision: JWT in httpOnly Cookies + Server-Side Session Validation

**Rationale**:
- **httpOnly cookies**: Prevents XSS access to session token
- **Secure flag**: HTTPS-only in production
- **SameSite=Lax**: CSRF protection
- **JWT**: Stateless token with user ID and expiration
- **Server-side validation**: Database lookup for revocation capability
- **Refresh tokens**: 7-day TTL, separate from access tokens

**Session Flow**:
1. User authenticates via Google OAuth
2. Backend creates session record in database
3. Backend generates JWT with session ID
4. JWT sent to frontend in httpOnly cookie
5. Frontend includes cookie in all requests
6. Backend validates JWT signature and checks session in database
7. Session extended on activity (30-minute inactivity timeout)

**JWT Structure**:
```json
{
  "sub": "user_id",
  "session_id": "session_uuid",
  "exp": 1704906000,
  "iat": 1704904200,
  "type": "access"
}
```

**Session Table**:
- Stores active sessions with user reference
- Includes CSRF token for double-submit cookie pattern
- Tracks last activity for timeout
- Records IP and user agent for security audit

**Alternatives Considered**:
- Pure server-side sessions: Rejected (requires sticky sessions, less scalable)
- Pure JWT (no database): Rejected (no revocation, session persistence issues)
- Redis sessions: Considered for future (current PostgreSQL sufficient for v1)

**Implementation Notes**:
- Use PyJWT for backend token generation
- NextAuth.js handles frontend cookie management
- CSRF token in both cookie and request header
- Session cleanup job removes expired sessions daily

---

## 4. OAuth Flow Patterns

### Google OAuth Flow

**Flow Type**: Authorization Code Flow with PKCE

**Steps**:
1. User clicks "Sign in with Google" button
2. Frontend redirects to Google authorization endpoint with PKCE code challenge
3. User authorizes app on Google
4. Google redirects to callback with authorization code
5. Backend exchanges code for tokens using PKCE code verifier
6. Backend creates user record (if new) or updates existing
7. Backend creates session and returns session cookie
8. Frontend redirects to dashboard

**Scopes Requested**:
- `openid`: OpenID Connect authentication
- `profile`: User's basic profile (name, avatar)
- `email`: User's email address

**Security Considerations**:
- PKCE prevents authorization code interception
- State parameter prevents CSRF
- Nonce in ID token prevents replay attacks

**Error Handling**:
- User denies permission: Redirect to login with error message
- Invalid code: Log security event, show error
- Token expiration: Automatic refresh using refresh token

### Xero OAuth Flow

**Flow Type**: Authorization Code Flow with offline_access

**Steps**:
1. Authenticated user clicks "Connect Xero" button
2. Frontend calls backend `/api/auth/xero/authorize`
3. Backend redirects to Xero authorization endpoint
4. User selects Xero organization and authorizes
5. Xero redirects to callback with authorization code
6. Backend exchanges code for tokens (includes refresh token)
7. Backend encrypts and stores tokens in database
8. Backend returns success with organization list
9. Frontend updates connection status indicator

**Scopes Requested**:
- `offline_access`: Enables refresh tokens
- `accounting.transactions`: Read/write invoices, payments
- `accounting.contacts`: Read/write contacts
- `accounting.settings`: Read organization settings
- `accounting.reports.read`: Access reports

**Multi-Organization Handling**:
- User can connect multiple Xero organizations
- Each organization stored as separate oauth_token record
- User selects active organization via dropdown
- Organization context included in all Xero API calls

**Token Refresh**:
- Xero access tokens expire after 30 minutes
- Refresh token used to obtain new access token
- Refresh automatic on API call if token expired
- Refresh token rotation on each refresh (single-use)

**Security Considerations**:
- State parameter tied to user session
- Tokens encrypted immediately after receipt
- Refresh tokens treated as highly sensitive
- Failed refresh triggers re-authorization

---

## 5. GDPR Compliance Requirements

### Data Collection and Storage

**Personal Data Collected**:
- Email address (from Google)
- Name and profile picture (from Google)
- OAuth tokens (Google, Xero)
- Session information (IP, user agent)

**Legal Basis**: Consent (user initiates OAuth flow)

**Data Minimization**:
- Only essential data collected
- No tracking pixels or analytics without consent
- OAuth tokens only stored if user completes flow

### User Rights Implementation

**Right to Access**:
- API endpoint: `GET /api/user/data-export`
- Returns JSON with all user data
- Includes account info, stored tokens (hashes only), session history

**Right to Erasure**:
- API endpoint: `DELETE /api/user/account`
- Cascading delete removes:
  - User record
  - OAuth tokens
  - Sessions
  - Encryption keys
- Audit log preserved (anonymized user ID)

**Right to Data Portability**:
- Export includes:
  - Account information (JSON)
  - OAuth connection history
  - Session logs (anonymized IPs)

### Data Retention

**Active Users**:
- Account data: Retained while account active
- Session data: 30 days
- Audit logs: 90 days

**Inactive Users**:
- Account marked inactive after 180 days no login
- Notification sent at 150 days
- Deletion after 365 days inactive (after final notification)

**Deleted Users**:
- OAuth tokens immediately revoked
- Encryption keys immediately destroyed
- Personal data deleted within 30 days
- Audit trail preserved with anonymized ID (compliance requirement)

### Consent Management

**Initial Consent**:
- Privacy policy link on login page
- Explicit consent checkbox for data processing
- Timestamp recorded in `gdpr_consent_at` field

**Consent Withdrawal**:
- User can revoke consent via account deletion
- OAuth permissions revoked at provider (Google, Xero)

### Data Security

**Encryption**:
- Tokens encrypted at rest (AES-256-GCM)
- TLS 1.2+ for all communication
- Database backups encrypted

**Access Controls**:
- Role-based access to user data
- Audit logging for all data access
- Multi-factor authentication for admin access

---

## 6. Testing Strategy

### Unit Tests
- Token encryption/decryption
- Session validation logic
- User model operations
- OAuth client configuration

### Integration Tests
- Google OAuth flow end-to-end
- Xero OAuth flow end-to-end
- Session creation and validation
- Token refresh logic
- GDPR data export

### Security Tests
- CSRF protection
- XSS prevention (httpOnly cookies)
- SQL injection (parameterized queries)
- Session fixation prevention
- Token encryption strength

### Performance Tests
- Session validation latency (<100ms target)
- OAuth callback processing (<3s target)
- Token encryption/decryption (<10ms target)
- Concurrent session handling (500 concurrent)

---

## 7. Deployment Considerations

### Environment Variables

**Frontend (.env.local)**:
```bash
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=<generated-secret>
NEXT_PUBLIC_API_URL=http://localhost:8000

GOOGLE_CLIENT_ID=<google-oauth-client-id>
GOOGLE_CLIENT_SECRET=<google-oauth-client-secret>
```

**Backend (.env)**:
```bash
DATABASE_URL=postgresql://user:pass@localhost:5432/xero_chatbot
ENCRYPTION_MASTER_KEY=<32-byte-hex-key>
JWT_SECRET=<jwt-signing-secret>
CORS_ORIGINS=http://localhost:3000

GOOGLE_CLIENT_ID=<google-oauth-client-id>
GOOGLE_CLIENT_SECRET=<google-oauth-client-secret>

XERO_CLIENT_ID=<xero-oauth-client-id>
XERO_CLIENT_SECRET=<xero-oauth-client-secret>
XERO_REDIRECT_URI=http://localhost:8000/api/auth/xero/callback
```

### Production Secrets Management
- Use AWS Secrets Manager or equivalent
- Automatic secret rotation
- Audit logging for secret access
- Separate secrets per environment (staging, production)

### Database Migration Strategy
- Alembic for schema migrations
- Separate encryption key rotation migration
- Zero-downtime deployments (blue-green)
- Backup before each migration

---

## Research Summary

**All technical unknowns resolved**:
✅ OAuth libraries selected (NextAuth.js, Authlib)  
✅ Encryption approach defined (AES-256-GCM)  
✅ Session management strategy established (JWT + database)  
✅ OAuth flows documented (Google, Xero)  
✅ GDPR compliance requirements mapped  
✅ Testing strategy defined  
✅ Deployment approach planned  

**No remaining NEEDS CLARIFICATION items**

**Ready to proceed to Phase 1 (Design & Contracts)**

---

**References**:
- [NextAuth.js Documentation](https://next-auth.js.org/)
- [Authlib Documentation](https://docs.authlib.org/)
- [Google OAuth 2.0 Playground](https://developers.google.com/oauthplayground/)
- [Xero OAuth 2.0 Documentation](https://developer.xero.com/documentation/guides/oauth2/overview)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [GDPR.eu - Right to Access](https://gdpr.eu/right-to-access/)
- [NIST Cryptographic Standards](https://csrc.nist.gov/publications/fips)
