# Architecture Visual Overview

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                                 │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                     FRONTEND (Next.js 15)                    │  │
│  │                                                              │  │
│  │  • React 19 Components                                       │  │
│  │  • TailwindCSS Styling                                       │  │
│  │  • NextAuth.js OAuth                                         │  │
│  │  • Session Management                                        │  │
│  │  • API Client with CSRF                                      │  │
│  │                                                              │  │
│  │  Pages:                    Components:                       │  │
│  │  - Landing (/)             - GoogleLoginButton               │  │
│  │  - Login                   - XeroConnectButton               │  │
│  │  - Chat Interface          - SessionProvider                 │  │
│  │  - OAuth Callbacks         - ChatInterface (planned)         │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ HTTPS (Cookies + CSRF Tokens)
                             │
┌────────────────────────────▼────────────────────────────────────────┐
│                      BACKEND (FastAPI)                              │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                        MIDDLEWARE                            │  │
│  │  • CORS (origin validation)                                  │  │
│  │  • Auth (session validation)                                 │  │
│  │  • CSRF (token validation)                                   │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                        ROUTES                                │  │
│  │  • /api/auth/google/login                                    │  │
│  │  • /api/auth/google/callback                                 │  │
│  │  • /api/auth/xero/authorize                                  │  │
│  │  • /api/auth/xero/callback                                   │  │
│  │  • /api/auth/session                                         │  │
│  │  • /api/auth/logout                                          │  │
│  │  • /api/chat/* (planned)                                     │  │
│  │  • /api/xero/* (planned)                                     │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                        SERVICES                              │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │  │
│  │  │    OAuth     │  │    Token     │  │   Session    │      │  │
│  │  │   Service    │  │   Service    │  │   Service    │      │  │
│  │  │              │  │              │  │              │      │  │
│  │  │  - Google    │  │  - Store     │  │  - Create    │      │  │
│  │  │  - Xero      │  │  - Retrieve  │  │  - Validate  │      │  │
│  │  │  - Callback  │  │  - Update    │  │  - Cleanup   │      │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │  │
│  │                                                              │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │  │
│  │  │ Encryption   │  │  Gemini AI   │  │     MCP      │      │  │
│  │  │   Service    │  │   Service    │  │   Client     │      │  │
│  │  │              │  │  (planned)   │  │  (planned)   │      │  │
│  │  │  - AES-256   │  │              │  │              │      │  │
│  │  │  - Per-user  │  │  - Chat      │  │  - JSON-RPC  │      │  │
│  │  │  - Key mgmt  │  │  - Streaming │  │  - Tools     │      │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                        MODELS                                │  │
│  │  • User (Google OAuth data)                                  │  │
│  │  • OAuthToken (encrypted tokens)                             │  │
│  │  • Session (JWT + CSRF)                                      │  │
│  │  • EncryptionKey (per-user keys)                             │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ SQLAlchemy ORM
                             │
┌────────────────────────────▼────────────────────────────────────────┐
│                     POSTGRESQL DATABASE                             │
│                                                                      │
│  Tables:                                                             │
│  • users              - User accounts & profiles                    │
│  • oauth_tokens       - Encrypted OAuth tokens                      │
│  • sessions           - Active user sessions                        │
│  • encryption_keys    - Per-user encryption keys                    │
│  • chat_history       - Chat messages (planned)                     │
│  • xero_cache         - Cached Xero data (planned)                  │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│                     EXTERNAL SERVICES                                │
│                                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │   Google     │  │     Xero     │  │   Gemini     │              │
│  │   OAuth      │  │    OAuth     │  │     AI       │              │
│  │              │  │              │  │              │              │
│  │  - Login     │  │  - Connect   │  │  - LLM       │              │
│  │  - Profile   │  │  - API       │  │  - Flash 2.5 │              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
│                                                                      │
│  ┌──────────────────────────────────────┐                           │
│  │      Xero MCP Server (planned)       │                           │
│  │  - Accounts CRUD                     │                           │
│  │  - Transactions                      │                           │
│  │  - Contacts                          │                           │
│  │  - Reports                           │                           │
│  └──────────────────────────────────────┘                           │
└──────────────────────────────────────────────────────────────────────┘
```

## Data Flow: OAuth Authentication

```
┌──────────┐                                    ┌──────────┐
│  User    │                                    │ Frontend │
└────┬─────┘                                    └────┬─────┘
     │                                               │
     │ 1. Click "Login with Google"                 │
     │──────────────────────────────────────────────▶
     │                                               │
     │                                          ┌────▼─────┐
     │                                          │ Backend  │
     │                                          └────┬─────┘
     │                                               │
     │ 2. Redirect to Google OAuth                  │
     │◀──────────────────────────────────────────────
     │                                               │
     │         ┌──────────┐                         │
     │────────▶│  Google  │                         │
     │ 3. Login│  OAuth   │                         │
     │◀────────│          │                         │
     │         └──────────┘                         │
     │                                               │
     │ 4. Redirect to backend with code             │
     │──────────────────────────────────────────────▶
     │                                               │
     │                                          5. Exchange
     │                                          code for
     │                                          tokens ──────▶ Google
     │                                               │
     │                                          6. Create/Update
     │                                          User in DB
     │                                               │
     │                                          7. Generate
     │                                          session + CSRF
     │                                          tokens
     │                                               │
     │ 8. Redirect to frontend with session         │
     │    (HttpOnly cookie)                         │
     │◀──────────────────────────────────────────────
     │                                               │
     │ 9. Access protected resources                │
     │    (with session + CSRF)                     │
     │──────────────────────────────────────────────▶
     │                                               │
```

## Database Schema Relationships

```
┌──────────────────────────┐
│         users            │
│                          │
│  • id (PK, UUID)         │
│  • email (UNIQUE)        │
│  • google_id (UNIQUE)    │
│  • display_name          │
│  • avatar_url            │
│  • created_at            │
│  • last_login_at         │
│  • is_active             │
│  • gdpr_consent_at       │
└────────────┬─────────────┘
             │
             │ 1:N
             │
      ┌──────┴───────┬──────────────┬───────────────┐
      │              │              │               │
      │              │              │               │
┌─────▼──────┐  ┌────▼────────┐  ┌─▼──────────┐  ┌─▼──────────────┐
│oauth_tokens│  │  sessions   │  │ encryption │  │  chat_history  │
│            │  │             │  │   _keys    │  │   (planned)    │
│• id (PK)   │  │• id (PK)    │  │            │  │                │
│• user_id   │  │• user_id    │  │• id (PK)   │  │• id (PK)       │
│  (FK)      │  │  (FK)       │  │• user_id   │  │• user_id (FK)  │
│• provider  │  │• session_   │  │  (FK)      │  │• message       │
│• tenant_id │  │  token      │  │• encrypted │  │• role          │
│• encrypted │  │• csrf_token │  │  _key      │  │• timestamp     │
│  _access_  │  │• ip_address │  │• salt      │  │                │
│  token     │  │• user_agent │  │• algorithm │  │                │
│• encrypted │  │• expires_at │  │            │  │                │
│  _refresh_ │  │• created_at │  │            │  │                │
│  token     │  │             │  │            │  │                │
│• expires_at│  │             │  │            │  │                │
│• scope     │  │             │  │            │  │                │
└────────────┘  └─────────────┘  └────────────┘  └────────────────┘

Note: One user can have multiple oauth_tokens (Google + multiple Xero tenants)
      One user has one encryption_key for all their tokens
      One user can have multiple active sessions
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   SECURITY LAYERS                           │
└─────────────────────────────────────────────────────────────┘

Layer 1: TRANSPORT SECURITY
  • HTTPS/TLS (production)
  • Secure cookie flags
  • SameSite=Lax cookies

Layer 2: AUTHENTICATION
  • OAuth 2.0 (Google, Xero)
  • State parameter validation
  • JWT sessions (30 min expiry)
  • Session token in HttpOnly cookie

Layer 3: AUTHORIZATION
  • User ID from validated session
  • Per-user resource access control
  • Tenant-scoped Xero operations

Layer 4: CSRF PROTECTION
  • CSRF tokens for mutations
  • X-CSRF-Token header validation
  • Double-cookie pattern

Layer 5: DATA ENCRYPTION
  • AES-256-GCM authenticated encryption
  • Per-user encryption keys
  • Master key derivation (PBKDF2)
  • Salt-based key uniqueness

Layer 6: APPLICATION SECURITY
  • Input validation (Pydantic)
  • SQL injection protection (ORM)
  • XSS prevention (React escaping)
  • Rate limiting (planned)
  • Audit logging (planned)

┌─────────────────────────────────────────────────────────────┐
│                   TOKEN ENCRYPTION FLOW                     │
└─────────────────────────────────────────────────────────────┘

Store Token:
  1. Generate user-specific salt
  2. Derive user key from master key + salt (PBKDF2)
  3. Encrypt token with AES-256-GCM
  4. Store: encrypted_token, salt, algorithm

Retrieve Token:
  1. Load encrypted_token, salt from DB
  2. Derive same user key from master key + salt
  3. Decrypt token with AES-256-GCM
  4. Return plaintext token for API calls

Benefits:
  • No plaintext tokens in database
  • Per-user keys enable key rotation
  • Authenticated encryption prevents tampering
  • Master key never stored, only in memory
```

## Component Interaction Flow

```
┌──────────────────────────────────────────────────────────────┐
│               TYPICAL USER INTERACTION FLOW                  │
└──────────────────────────────────────────────────────────────┘

1. INITIAL AUTHENTICATION
   Frontend             Backend              Database         Google
      │                    │                    │               │
      │  GET /login        │                    │               │
      │───────────────────▶│                    │               │
      │                    │  Redirect to       │               │
      │◀───────────────────│  Google OAuth      │               │
      │                    │                    │               │
      │  Login & consent   │                    │               │
      │────────────────────┼────────────────────┼──────────────▶│
      │◀───────────────────┼────────────────────┼───────────────│
      │  Callback w/ code  │                    │               │
      │────────────────────▶│                    │               │
      │                    │  Exchange code     │               │
      │                    │────────────────────┼──────────────▶│
      │                    │◀───────────────────┼───────────────│
      │                    │  Create/update user│               │
      │                    │───────────────────▶│               │
      │                    │  Store session     │               │
      │                    │───────────────────▶│               │
      │  Session cookie    │                    │               │
      │◀───────────────────│                    │               │

2. CONNECT XERO ACCOUNT
   Frontend             Backend              Database          Xero
      │                    │                    │               │
      │  POST /xero/auth   │                    │               │
      │───────────────────▶│                    │               │
      │  (with session)    │                    │               │
      │                    │  Validate session  │               │
      │                    │───────────────────▶│               │
      │                    │  Generate auth URL │               │
      │  Auth URL          │                    │               │
      │◀───────────────────│                    │               │
      │  Open auth URL     │                    │               │
      │────────────────────┼────────────────────┼──────────────▶│
      │  Login & consent   │                    │               │
      │◀───────────────────┼────────────────────┼───────────────│
      │  Callback w/ code  │                    │               │
      │────────────────────▶│                    │               │
      │                    │  Exchange code     │               │
      │                    │────────────────────┼──────────────▶│
      │                    │◀───────────────────┼───────────────│
      │                    │  Get tenants       │               │
      │                    │────────────────────┼──────────────▶│
      │                    │◀───────────────────┼───────────────│
      │                    │  Encrypt & store   │               │
      │                    │  tokens per tenant │               │
      │                    │───────────────────▶│               │
      │  Success response  │                    │               │
      │◀───────────────────│                    │               │

3. CHAT WITH AI (PLANNED)
   Frontend             Backend              Database     Gemini/Xero
      │                    │                    │               │
      │  POST /chat/message│                    │               │
      │  (session + CSRF)  │                    │               │
      │───────────────────▶│                    │               │
      │                    │  Validate tokens   │               │
      │                    │───────────────────▶│               │
      │                    │  Load context      │               │
      │                    │───────────────────▶│               │
      │                    │  Call Gemini AI    │               │
      │                    │────────────────────┼──────────────▶│
      │                    │◀───────────────────┼───────────────│
      │                    │  If needs Xero data│               │
      │                    │  Decrypt tokens    │               │
      │                    │───────────────────▶│               │
      │                    │  Call Xero MCP     │               │
      │                    │────────────────────┼──────────────▶│
      │                    │◀───────────────────┼───────────────│
      │                    │  Save to history   │               │
      │                    │───────────────────▶│               │
      │  Streaming response│                    │               │
      │◀───────────────────│                    │               │
```

---

**Status:** As of Phase 3.4 completion  
**Last Updated:** 2025-01-XX
