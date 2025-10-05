# Implementation Plan: OAuth Authentication & Credentials Management

**Branch**: `001-oauth-authentication` | **Date**: 2025-01-10 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `/specs/oauth-authentication/spec.md`

## Execution Flow (/plan command scope)
```
1. Load feature spec from Input path ✓
2. Fill Technical Context ✓
   → Project Type: Web application (Next.js frontend + FastAPI backend)
   → Structure Decision: Separate frontend/backend
3. Fill Constitution Check section ✓
4. Evaluate Constitution Check section ✓
   → No violations detected
   → Progress: Initial Constitution Check PASS
5. Execute Phase 0 → research.md ✓
   → All technical decisions resolved from clarifications
6. Execute Phase 1 → contracts, data-model.md, quickstart.md, AGENTS.md ✓
7. Re-evaluate Constitution Check section ✓
   → No new violations
   → Progress: Post-Design Constitution Check PASS
8. Plan Phase 2 → Describe task generation approach ✓
9. STOP - Ready for /tasks command ✓
```

**IMPORTANT**: The /plan command STOPS here. Phase 2 is executed by `/tasks` command.

---

## Summary

**Primary Requirement**: Enable users to securely authenticate using Google OAuth 2.0 and connect their Xero account via Xero OAuth 2.0, with all credentials encrypted and stored in the backend database.

**Technical Approach**: 
- Frontend: Next.js 15 with Server Components for Google OAuth button and Xero authorization flow
- Backend: FastAPI with OAuth 2.0 client libraries, secure token storage with encryption
- Database: PostgreSQL with encrypted credential fields
- Session Management: JWT-based sessions with refresh tokens (7-day TTL)
- Security: TLS 1.2+, encrypted at rest, httpOnly cookies, CSRF protection

---

## Technical Context

**Language/Version**: 
- Frontend: TypeScript 5.4+ / Next.js 15+ / React 19+
- Backend: Python 3.12+ / FastAPI 0.110+

**Primary Dependencies**: 
- Frontend: next-auth (OAuth), @next/font, zod (validation)
- Backend: fastapi, uvicorn, authlib (OAuth client), cryptography (encryption), pydantic, sqlalchemy, psycopg2-binary

**Storage**: PostgreSQL 16+ (users, oauth_tokens, sessions tables)

**Testing**: 
- Frontend: Vitest + React Testing Library
- Backend: Pytest + pytest-asyncio + httpx

**Target Platform**: 
- Frontend: Vercel (Next.js deployment)
- Backend: Docker container (Railway/Fly.io)
- Database: PostgreSQL managed service

**Project Type**: Web application (frontend + backend separation)

**Performance Goals**: 
- OAuth flow completion: < 3 seconds
- Session validation: < 100ms
- Token refresh: < 500ms

**Constraints**: 
- All credentials encrypted at rest (AES-256)
- No sensitive data in frontend
- GDPR compliance (right to erasure, data export)
- 30-minute session timeout
- 7-day refresh token TTL

**Scale/Scope**: 
- Expected users: 1,000-10,000 initial users
- Concurrent sessions: 100-500
- OAuth providers: 2 (Google, Xero)

---

## Constitution Check

### Initial Constitution Check ✅ PASS

**Modern Stack Excellence**:
- ✅ Next.js 15+ with App Router and Server Components
- ✅ TypeScript strict mode
- ✅ Minimal dependencies (only essential OAuth/encryption libraries)

**Security-First Development**:
- ✅ OAuth 2.0 for all authentication (no passwords)
- ✅ Credentials encrypted at rest (AES-256)
- ✅ httpOnly cookies for sessions
- ✅ CSRF protection with double-submit cookie
- ✅ TLS 1.2+ for all communication

**Backend Excellence**:
- ✅ FastAPI with async-first design
- ✅ UV for dependency management
- ✅ Pydantic V2 for validation
- ✅ SQLAlchemy for ORM

**Test-First Development**:
- ✅ TDD approach: tests written before implementation
- ✅ Target: 80%+ unit coverage, 70%+ integration coverage

**Performance Standards**:
- ✅ Response time targets defined (<100ms session validation)
- ✅ OAuth flow optimized for speed

**No Violations Detected** - Architecture aligns with constitution principles.

### Post-Design Constitution Check ✅ PASS

After completing Phase 1 design:
- ✅ No additional complexity introduced
- ✅ Standard OAuth patterns used
- ✅ Database schema normalized (3NF)
- ✅ API contracts follow REST conventions
- ✅ All deviations justified in Complexity Tracking (none required)

---

## Project Structure

### Documentation (this feature)
```
specs/001-oauth-authentication/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0: Technology decisions
├── data-model.md        # Phase 1: Database schema
├── quickstart.md        # Phase 1: Setup and test guide
├── contracts/           # Phase 1: API contracts (OpenAPI)
│   ├── auth-api.yaml    # Authentication endpoints
│   └── session-api.yaml # Session management endpoints
├── prompts/             # PHR records for this feature
└── tasks.md             # Phase 2: Implementation tasks (created by /tasks)
```

### Source Code (repository root)

```
# Frontend (Next.js)
frontend/
├── src/
│   ├── app/
│   │   ├── auth/
│   │   │   ├── login/
│   │   │   │   └── page.tsx          # Google OAuth login page
│   │   │   ├── callback/
│   │   │   │   └── page.tsx          # OAuth callback handler
│   │   │   └── xero-callback/
│   │   │       └── page.tsx          # Xero OAuth callback
│   │   ├── api/
│   │   │   └── auth/
│   │   │       └── [...nextauth]/
│   │   │           └── route.ts      # NextAuth.js API routes
│   │   └── layout.tsx                # Root layout with auth context
│   ├── components/
│   │   └── auth/
│   │       ├── GoogleLoginButton.tsx  # Google sign-in button
│   │       ├── XeroConnectButton.tsx  # Xero authorization button
│   │       └── SessionProvider.tsx    # Auth context provider
│   ├── lib/
│   │   ├── auth.ts                   # Auth configuration
│   │   └── api-client.ts             # Backend API client
│   └── types/
│       └── auth.ts                   # TypeScript types
├── tests/
│   ├── integration/
│   │   └── auth-flow.test.ts         # OAuth flow integration tests
│   └── unit/
│       └── components/
│           └── auth/                 # Component unit tests
└── package.json

# Backend (FastAPI)
backend/
├── app/
│   ├── main.py                       # FastAPI application entry
│   ├── config.py                     # Configuration (env vars)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                   # User model
│   │   ├── oauth_token.py            # OAuth token model
│   │   └── session.py                # Session model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py                   # Pydantic schemas
│   │   ├── auth.py                   # Auth request/response schemas
│   │   └── token.py                  # Token schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── oauth_service.py          # OAuth flow logic
│   │   ├── token_service.py          # Token encryption/storage
│   │   ├── session_service.py        # Session management
│   │   └── encryption_service.py     # AES encryption utilities
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py                   # Auth endpoints
│   │   └── session.py                # Session endpoints
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── auth_middleware.py        # Session validation
│   │   └── csrf_middleware.py        # CSRF protection
│   ├── database/
│   │   ├── __init__.py
│   │   ├── base.py                   # Base model, session
│   │   └── migrations/               # Alembic migrations
│   └── utils/
│       ├── __init__.py
│       └── crypto.py                 # Encryption utilities
├── tests/
│   ├── conftest.py                   # Pytest fixtures
│   ├── test_oauth_flow.py            # OAuth integration tests
│   ├── test_token_encryption.py      # Encryption tests
│   └── test_session_management.py    # Session tests
├── requirements.txt                   # Dependencies
├── pyproject.toml                    # Project config (UV)
└── alembic.ini                       # Migration config

# Shared
.env.example                          # Environment variable template
docker-compose.yml                    # Local development setup
```

**Structure Decision**: Web application with separate frontend and backend. Next.js handles UI and OAuth initiation, FastAPI handles OAuth callbacks, token storage, and session management. This separation ensures security (secrets never in frontend) and aligns with modern web architecture patterns.

---

## Phase 0: Outline & Research

### Research Tasks Completed

All technical decisions were resolved during the clarification phase. Key research findings documented in `research.md`:

1. **OAuth Library Selection**
   - Decision: NextAuth.js for frontend, Authlib for backend
   - Rationale: Industry-standard libraries with OAuth 2.0 support
   - Alternatives: Custom OAuth implementation (rejected - reinventing wheel)

2. **Token Encryption**
   - Decision: AES-256-GCM with per-user encryption keys
   - Rationale: FIPS-compliant, authenticated encryption
   - Alternatives: AES-CBC (rejected - no authentication), RSA (rejected - performance)

3. **Session Storage**
   - Decision: JWT in httpOnly cookies + server-side session validation
   - Rationale: Stateless tokens with server-side revocation capability
   - Alternatives: Server-only sessions (rejected - scalability), pure JWT (rejected - no revocation)

4. **Database Choice**
   - Decision: PostgreSQL 16 with encrypted columns
   - Rationale: ACID compliance, native encryption support, JSON support
   - Alternatives: MongoDB (rejected - ACID), MySQL (rejected - weaker encryption)

5. **Google OAuth Flow**
   - Decision: Authorization Code Flow with PKCE
   - Rationale: Most secure flow, prevents authorization code interception
   - Alternatives: Implicit flow (rejected - deprecated)

6. **Xero OAuth Flow**
   - Decision: Authorization Code Flow with offline_access scope
   - Rationale: Enables refresh tokens for persistent connection
   - Alternatives: Client credentials (rejected - user context needed)

**Output**: `research.md` with all technical decisions documented

---

## Phase 1: Design & Contracts

### 1. Data Model (data-model.md)

#### Entity: User
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,  -- Gmail address
    google_id VARCHAR(255) UNIQUE NOT NULL,  -- Google user ID
    display_name VARCHAR(255),
    avatar_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE,
    gdpr_consent_at TIMESTAMP WITH TIME ZONE  -- GDPR compliance
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_google_id ON users(google_id);
```

#### Entity: OAuth Token
```sql
CREATE TABLE oauth_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider VARCHAR(50) NOT NULL,  -- 'google' or 'xero'
    access_token_encrypted BYTEA NOT NULL,  -- AES-256 encrypted
    refresh_token_encrypted BYTEA,  -- AES-256 encrypted
    token_type VARCHAR(50),
    expires_at TIMESTAMP WITH TIME ZONE,
    scope TEXT[],  -- Array of granted scopes
    xero_tenant_id VARCHAR(255),  -- For Xero multi-org
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, provider, xero_tenant_id)  -- One token per provider per tenant
);

CREATE INDEX idx_oauth_tokens_user_provider ON oauth_tokens(user_id, provider);
CREATE INDEX idx_oauth_tokens_expires_at ON oauth_tokens(expires_at);
```

#### Entity: Session
```sql
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) UNIQUE NOT NULL,  -- JWT token hash
    csrf_token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    last_activity_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_token ON sessions(token);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);
```

#### Entity: Encryption Keys (per-user)
```sql
CREATE TABLE encryption_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    key_encrypted BYTEA NOT NULL,  -- Master key encrypted with app key
    salt BYTEA NOT NULL,  -- For key derivation
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    rotated_at TIMESTAMP WITH TIME ZONE,
    UNIQUE(user_id)
);
```

### 2. API Contracts (contracts/)

#### Auth API Contract (auth-api.yaml)
```yaml
openapi: 3.1.0
info:
  title: OAuth Authentication API
  version: 1.0.0
  description: Authentication and credential management endpoints

paths:
  /api/auth/google/login:
    get:
      summary: Initiate Google OAuth flow
      description: Redirects user to Google authorization page
      responses:
        '302':
          description: Redirect to Google OAuth
          headers:
            Location:
              schema:
                type: string
                format: uri
              description: Google authorization URL

  /api/auth/google/callback:
    get:
      summary: Handle Google OAuth callback
      description: Exchange authorization code for tokens
      parameters:
        - name: code
          in: query
          required: true
          schema:
            type: string
        - name: state
          in: query
          required: true
          schema:
            type: string
      responses:
        '302':
          description: Redirect to app with session cookie
          headers:
            Set-Cookie:
              schema:
                type: string
              description: Session cookie (httpOnly, secure)
            Location:
              schema:
                type: string
              description: App dashboard URL
        '400':
          $ref: '#/components/responses/BadRequest'
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/auth/xero/authorize:
    post:
      summary: Initiate Xero OAuth flow
      description: Redirects user to Xero authorization page
      security:
        - sessionAuth: []
      responses:
        '302':
          description: Redirect to Xero OAuth
          headers:
            Location:
              schema:
                type: string
                format: uri
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/auth/xero/callback:
    get:
      summary: Handle Xero OAuth callback
      description: Exchange authorization code for Xero tokens
      parameters:
        - name: code
          in: query
          required: true
          schema:
            type: string
        - name: state
          in: query
          required: true
          schema:
            type: string
      responses:
        '200':
          description: Xero connection successful
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/XeroConnectionSuccess'
        '400':
          $ref: '#/components/responses/BadRequest'

  /api/auth/session:
    get:
      summary: Get current session info
      security:
        - sessionAuth: []
      responses:
        '200':
          description: Session information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/SessionInfo'
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/auth/logout:
    post:
      summary: Logout user
      description: Invalidate session and clear cookies
      security:
        - sessionAuth: []
      responses:
        '200':
          description: Logout successful
          content:
            application/json:
              schema:
                type: object
                properties:
                  message:
                    type: string
                    example: Logged out successfully

components:
  schemas:
    SessionInfo:
      type: object
      properties:
        user:
          type: object
          properties:
            id:
              type: string
              format: uuid
            email:
              type: string
              format: email
            displayName:
              type: string
            avatarUrl:
              type: string
              format: uri
        xeroConnected:
          type: boolean
        expiresAt:
          type: string
          format: date-time

    XeroConnectionSuccess:
      type: object
      properties:
        connected:
          type: boolean
          example: true
        tenants:
          type: array
          items:
            type: object
            properties:
              tenantId:
                type: string
              tenantName:
                type: string
              tenantType:
                type: string

  responses:
    BadRequest:
      description: Bad request
      content:
        application/json:
          schema:
            type: object
            properties:
              error:
                type: string
              detail:
                type: string

    Unauthorized:
      description: Unauthorized
      content:
        application/json:
          schema:
            type: object
            properties:
              error:
                type: string
                example: Unauthorized

  securitySchemes:
    sessionAuth:
      type: apiKey
      in: cookie
      name: session_token
```

### 3. Quickstart Guide (quickstart.md)

See `quickstart.md` for:
- Local development setup
- Environment variable configuration
- Database initialization
- Running tests
- OAuth provider setup (Google Cloud Console, Xero Developer Portal)

### 4. Agent Context Update

Executing: `.specify/scripts/powershell/update-agent-context.ps1 -AgentType copilot`

Updates `AGENTS.md` with:
- OAuth authentication feature context
- Google OAuth and Xero OAuth integration
- FastAPI + Next.js authentication patterns
- Recent changes: OAuth implementation added

---

## Phase 2: Task Planning Approach

**Task Generation Strategy** (executed by `/tasks` command):

1. **Load Template**: Use `.specify/templates/tasks-template.md` as base

2. **Generate Tasks from Contracts**:
   - Each API endpoint → contract test task [P]
   - Example: "Create contract test for /api/auth/google/callback"

3. **Generate Tasks from Data Model**:
   - Each entity → model creation task [P]
   - Example: "Create User model with SQLAlchemy"
   - Example: "Create migration script for users table"

4. **Generate Tasks from User Stories**:
   - Each acceptance scenario → integration test task
   - Example: "Test: User can sign in with Google and get session"

5. **Generate Implementation Tasks**:
   - Google OAuth flow (backend + frontend)
   - Xero OAuth flow (backend + frontend)
   - Token encryption service
   - Session management middleware
   - CSRF protection

**Ordering Strategy**:
- TDD order: Contract tests → Model tests → Integration tests → Implementation
- Dependency order: Database setup → Models → Services → Routes → Frontend
- Mark [P] for parallel execution (independent tasks)

**Estimated Output**: 30-35 numbered, ordered tasks in tasks.md

**IMPORTANT**: This phase is executed by the `/tasks` command, NOT by `/plan`

---

## Phase 3+: Future Implementation

**Phase 3**: Task execution (`/tasks` command creates tasks.md)  
**Phase 4**: Implementation (execute tasks.md following TDD principles)  
**Phase 5**: Validation (run tests, execute quickstart.md, performance checks)

---

## Complexity Tracking

**No deviations from constitution detected.**

All architectural decisions align with project principles:
- OAuth 2.0 is industry standard (not custom complexity)
- Token encryption is security requirement (justified)
- Separate frontend/backend is standard web pattern (aligned)
- Database normalization follows best practices (aligned)

---

## Progress Tracking

**Phase Status**:
- [x] Phase 0: Research complete
- [x] Phase 1: Design complete
- [x] Phase 2: Task planning approach defined
- [ ] Phase 3: Tasks generated (`/tasks` command)
- [ ] Phase 4: Implementation complete
- [ ] Phase 5: Validation passed

**Gate Status**:
- [x] Initial Constitution Check: PASS
- [x] Post-Design Constitution Check: PASS
- [x] All NEEDS CLARIFICATION resolved
- [x] Complexity deviations documented (none)

---

*Based on Constitution v1.0.0 - See `docs/constitution.md`*
*Feature Spec: `specs/oauth-authentication/spec.md`*
*Ready for `/tasks` command to generate implementation tasks*
