# Xero Chatbot - Project Structure

## Complete File Tree (Implemented Files)

```
SDD-Hello_World/
│
├── 📄 IMPLEMENTATION_SUMMARY.md       ⭐ Comprehensive implementation summary
├── 📄 ARCHITECTURE_VISUAL.md          ⭐ Architecture diagrams and flows
├── 📄 PROJECT_STRUCTURE.md            ⭐ This file
│
├── 📁 backend/                         🐍 Python FastAPI Backend
│   ├── 📄 main.py                     ✅ FastAPI app entry point
│   ├── 📄 pyproject.toml              ✅ Dependencies (UV)
│   ├── 📄 uv.lock                     ✅ Locked dependencies
│   ├── 📄 alembic.ini                 ✅ Alembic config
│   ├── 📄 .env.example                ✅ Environment template
│   │
│   ├── 📁 app/
│   │   ├── 📄 __init__.py             ✅ App package init
│   │   ├── 📄 config.py               ✅ Settings with Pydantic
│   │   ├── 📄 database.py             ✅ SQLAlchemy setup
│   │   │
│   │   ├── 📁 models/                 📊 Database Models
│   │   │   ├── 📄 __init__.py         ✅
│   │   │   ├── 📄 user.py             ✅ User model (Google OAuth)
│   │   │   ├── 📄 oauth_token.py      ✅ Encrypted tokens
│   │   │   ├── 📄 session.py          ✅ JWT sessions
│   │   │   └── 📄 encryption_key.py   ✅ Per-user keys
│   │   │
│   │   ├── 📁 schemas/                📋 Pydantic Schemas
│   │   │   ├── 📄 __init__.py         ✅
│   │   │   ├── 📄 user.py             ✅ User schemas
│   │   │   ├── 📄 auth.py             ✅ OAuth schemas
│   │   │   └── 📄 token.py            ✅ Token schemas
│   │   │
│   │   ├── 📁 services/               🛠️  Business Logic
│   │   │   ├── 📄 __init__.py         ✅
│   │   │   ├── 📄 oauth_service.py    ✅ OAuth flow handling
│   │   │   ├── 📄 token_service.py    ✅ Token CRUD
│   │   │   ├── 📄 session_service.py  ✅ Session management
│   │   │   └── 📄 encryption_service.py ✅ AES-256-GCM encryption
│   │   │
│   │   ├── 📁 routes/                 🌐 API Endpoints
│   │   │   ├── 📄 __init__.py         ✅
│   │   │   ├── 📄 auth.py             ✅ OAuth endpoints
│   │   │   └── 📄 session.py          ✅ Session endpoints
│   │   │
│   │   └── 📁 middleware/             🛡️  Security Middleware
│   │       ├── 📄 __init__.py         ✅
│   │       ├── 📄 auth_middleware.py  ✅ Authentication
│   │       └── 📄 csrf_middleware.py  ✅ CSRF protection
│   │
│   ├── 📁 database/
│   │   └── 📁 migrations/             🗄️  Alembic Migrations
│   │       └── 📄 env.py              ✅ Migration env
│   │
│   └── 📁 tests/                      🧪 Backend Tests
│       ├── 📄 __init__.py             ✅
│       ├── 📄 conftest.py             ✅ Test fixtures
│       │
│       ├── 📁 contract/               ✅ API Contract Tests
│       │   ├── 📄 test_auth_google_login.py
│       │   ├── 📄 test_auth_google_callback.py
│       │   ├── 📄 test_auth_xero_authorize.py
│       │   ├── 📄 test_auth_xero_callback.py
│       │   ├── 📄 test_auth_session.py
│       │   └── 📄 test_auth_logout.py
│       │
│       └── 📁 integration/            ✅ Integration Tests
│           ├── 📄 test_google_oauth_flow.py
│           ├── 📄 test_xero_oauth_flow.py
│           ├── 📄 test_session_management.py
│           ├── 📄 test_token_encryption.py
│           └── 📄 test_gdpr_export.py
│
├── 📁 frontend/                        ⚛️  Next.js 15 Frontend
│   ├── 📄 package.json                ✅ Dependencies
│   ├── 📄 next.config.ts              ✅ Next.js config
│   ├── 📄 tsconfig.json               ✅ TypeScript config
│   ├── 📄 tailwind.config.ts          ✅ TailwindCSS config
│   ├── 📄 vitest.config.ts            ✅ Vitest config
│   ├── 📄 vitest.setup.ts             ✅ Test setup
│   ├── 📄 middleware.ts               ✅ Route protection
│   ├── 📄 .env.local.example          ✅ Environment template
│   │
│   ├── 📁 app/                        📄 Pages (App Router)
│   │   ├── 📄 layout.tsx              ✅ Root layout
│   │   ├── 📄 page.tsx                ✅ Landing page
│   │   │
│   │   ├── 📁 auth/                   🔐 Auth Pages
│   │   │   ├── 📁 login/
│   │   │   │   └── 📄 page.tsx        ✅ Login page
│   │   │   ├── 📁 callback/
│   │   │   │   └── 📄 page.tsx        ✅ OAuth callback
│   │   │   └── 📁 xero-callback/
│   │   │       └── 📄 page.tsx        ✅ Xero callback
│   │   │
│   │   └── 📁 api/                    🌐 API Routes
│   │       └── 📁 auth/[...nextauth]/
│   │           └── 📄 route.ts        ✅ NextAuth handler
│   │
│   ├── 📁 components/                 🧩 React Components
│   │   └── 📁 auth/
│   │       ├── 📄 GoogleLoginButton.tsx     ✅
│   │       ├── 📄 XeroConnectButton.tsx     ✅
│   │       └── 📄 SessionProvider.tsx       ✅
│   │
│   ├── 📁 hooks/                      🪝 Custom Hooks
│   │   ├── 📄 useSession.ts           ✅ Session hook
│   │   └── 📄 useXeroConnection.ts    ✅ Xero connection hook
│   │
│   ├── 📁 lib/                        🔧 Utilities
│   │   ├── 📄 auth.ts                 ✅ NextAuth config
│   │   ├── 📄 api-client.ts           ✅ API client with CSRF
│   │   └── 📄 xero-provider.ts        ✅ Xero OAuth provider
│   │
│   └── 📁 tests/                      🧪 Frontend Tests
│       ├── 📁 components/             ✅ Component Tests
│       │   ├── 📄 GoogleLoginButton.test.tsx
│       │   └── 📄 XeroConnectButton.test.tsx
│       │
│       └── 📁 integration/            ✅ Integration Tests
│           └── 📄 auth-flow.test.ts
│
├── 📁 docs/                           📚 Documentation
│   ├── 📄 constitution.md             ✅ Project principles
│   │
│   └── 📁 prompts/                    📝 Development History (PHR)
│       └── (Prompt history records)
│
├── 📁 specs/                          📋 Feature Specifications
│   ├── 📁 oauth-authentication/       ✅ OAuth Feature
│   │   ├── 📄 spec.md                 ✅ Requirements
│   │   ├── 📄 plan.md                 ✅ Architecture
│   │   ├── 📄 tasks.md                ✅ Implementation tasks
│   │   ├── 📄 data-model.md           ✅ Database schema
│   │   ├── 📄 api-contracts.md        ✅ API endpoints
│   │   ├── 📄 quickstart.md           ✅ Setup guide
│   │   └── 📁 prompts/                📝 Feature history
│   │
│   ├── 📁 chatbot-interface/          ✅ Chatbot Feature
│   │   ├── 📄 spec.md                 ✅ Requirements
│   │   ├── 📄 plan.md                 ✅ Architecture
│   │   └── 📁 prompts/                📝 Feature history
│   │
│   ├── 📁 xero-integration/           ✅ Xero Feature
│   │   ├── 📄 spec.md                 ✅ Requirements
│   │   ├── 📄 plan.md                 ✅ Architecture
│   │   └── 📁 prompts/                📝 Feature history
│   │
│   └── 📁 json-rpc-mcp/               ✅ MCP Feature
│       ├── 📄 spec.md                 ✅ Requirements
│       ├── 📄 plan.md                 ✅ Architecture
│       └── 📁 prompts/                📝 Feature history
│
└── 📁 .specify/                       🔧 Spec Kit Templates
    ├── 📁 templates/                  📋 Document templates
    └── 📁 scripts/                    🛠️  Automation scripts
```

## Implementation Status Legend

```
✅ Implemented & Complete
⚠️  Partially Implemented
⏳ Not Started (Planned)
```

## Key Files Summary

### Backend Core (11 files)
- `main.py` - FastAPI application entry point
- `config.py` - Environment configuration
- `database.py` - SQLAlchemy setup

### Database Models (4 files)
- `user.py` - User accounts with Google OAuth
- `oauth_token.py` - Encrypted OAuth tokens
- `session.py` - JWT sessions with CSRF
- `encryption_key.py` - Per-user encryption keys

### Services (4 files)
- `oauth_service.py` - OAuth flow orchestration
- `token_service.py` - Token CRUD operations
- `session_service.py` - Session management
- `encryption_service.py` - AES-256-GCM encryption

### API Routes (2 files)
- `auth.py` - 6 OAuth endpoints
- `session.py` - 2 session endpoints

### Middleware (2 files)
- `auth_middleware.py` - Authentication
- `csrf_middleware.py` - CSRF protection

### Frontend Core (11 files)
- `layout.tsx` - Root layout with providers
- `page.tsx` - Landing page
- `login/page.tsx` - Login page
- `callback/page.tsx` - OAuth callback
- `xero-callback/page.tsx` - Xero callback

### Components (3 files)
- `GoogleLoginButton.tsx` - Google login
- `XeroConnectButton.tsx` - Xero connection
- `SessionProvider.tsx` - Session context

### Hooks & Utils (5 files)
- `useSession.ts` - Session hook
- `useXeroConnection.ts` - Xero hook
- `auth.ts` - NextAuth config
- `api-client.ts` - API client
- `xero-provider.ts` - Xero OAuth

### Tests (14 files)
- 6 Backend contract tests
- 5 Backend integration tests
- 3 Frontend tests

### Documentation (20+ files)
- Constitution
- 4 Feature specs
- 4 Architecture plans
- 4 Task breakdowns
- Supporting docs

## Total Files Created

- **Backend:** 40 Python files (~5,100 lines)
- **Frontend:** 22 TypeScript files (~2,300 lines)
- **Docs:** 24+ Markdown files (~8,600 lines)
- **Tests:** 14 test files
- **Config:** 10+ configuration files

**Total: ~86 files, ~16,000 lines of code**

## File Size Distribution

```
Backend Python Files:
  ├─ Services:     ~150-300 lines each (large)
  ├─ Routes:       ~300-400 lines (medium-large)
  ├─ Models:       ~40-60 lines each (small)
  ├─ Middleware:   ~80-120 lines each (small)
  └─ Tests:        ~100-200 lines each (medium)

Frontend TypeScript Files:
  ├─ Pages:        ~80-150 lines each (medium)
  ├─ Components:   ~60-100 lines each (small-medium)
  ├─ Hooks:        ~80-120 lines each (medium)
  ├─ Utils:        ~120-180 lines each (medium)
  └─ Tests:        ~80-120 lines each (medium)

Documentation Files:
  ├─ Specs:        ~200-400 lines each (large)
  ├─ Plans:        ~800-1200 lines each (very large)
  ├─ Tasks:        ~400-600 lines each (large)
  └─ Contracts:    ~300-500 lines each (large)
```

## Next Files to Create

### Phase 3 Completion:
⏳ `backend/database/migrations/versions/001_initial_schema.py`
⏳ Test results and fixes

### Phase 4 - Chatbot Interface:
⏳ `frontend/app/chat/page.tsx`
⏳ `frontend/components/chat/ChatInterface.tsx`
⏳ `frontend/components/chat/MessageList.tsx`
⏳ `frontend/components/chat/MessageInput.tsx`
⏳ `frontend/components/chat/CalculatorWidget.tsx`

### Phase 5 - Gemini Integration:
⏳ `backend/app/services/gemini_service.py`
⏳ `backend/app/routes/chat.py`
⏳ `backend/app/models/chat_history.py`

### Phase 6 - Xero MCP:
⏳ `backend/app/services/mcp_client.py`
⏳ `backend/app/services/xero_service.py`
⏳ `backend/app/routes/xero.py`

### Phase 7 - Agent Framework:
⏳ `backend/app/services/agent_service.py`
⏳ `backend/app/services/openai_service.py`

---

**Last Updated:** 2025-01-XX  
**Phase:** 3.4 Complete, 3.5-3.6 Remaining  
**Overall Progress:** ~45%
