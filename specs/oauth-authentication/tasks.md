# Tasks: OAuth Authentication & Credentials Management

**Input**: Design documents from `/specs/oauth-authentication/`  
**Prerequisites**: plan.md ✓, research.md ✓, spec.md ✓  
**Branch**: `001-oauth-authentication`  
**Estimated Tasks**: 35 tasks  
**Estimated Duration**: 2-3 weeks

## Execution Flow (main)
```
1. Load plan.md from feature directory ✓
   → Tech stack: Next.js 15 + FastAPI + PostgreSQL
   → Structure: Separate frontend/backend
2. Load optional design documents ✓
   → data-model.md: 4 entities (users, oauth_tokens, sessions, encryption_keys)
   → contracts/: 6 API endpoints
   → research.md: OAuth libraries, encryption, sessions
3. Generate tasks by category ✓
   → Setup: Database, dependencies, environment
   → Tests: Contract tests, integration tests (TDD)
   → Core: Models, services, OAuth flows
   → Integration: Middleware, encryption, sessions
   → Polish: Unit tests, security audit, docs
4. Apply task rules ✓
   → Different files = [P] parallel
   → Same file = sequential
   → Tests before implementation
5. Number tasks sequentially (T001-T035) ✓
6. Generate dependency graph ✓
7. Create parallel execution examples ✓
8. Validate task completeness ✓
   → All endpoints have tests ✓
   → All entities have models ✓
   → All OAuth flows implemented ✓
9. Return: SUCCESS (tasks ready for execution) ✓
```

---

## Format: `[ID] [P?] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- Exact file paths included in descriptions
- Web app structure: `backend/` and `frontend/` directories

---

## Phase 3.1: Setup & Infrastructure (Days 1-2)

### Backend Setup
- [x] **T001** [P] Create PostgreSQL database `xero_chatbot` and configure connection in `backend/.env`
- [x] **T002** [P] Initialize FastAPI project structure in `backend/` with UV (`pyproject.toml`, main.py, config.py)
- [x] **T003** [P] Install backend dependencies: fastapi, uvicorn, authlib, sqlalchemy, psycopg2-binary, cryptography, pydantic, alembic, pytest
- [x] **T004** [P] Configure Alembic for database migrations in `backend/database/migrations/`
- [x] **T005** [P] Create initial migration for database schema in `backend/database/migrations/versions/001_initial_schema.py`

### Frontend Setup
- [x] **T006** [P] Initialize Next.js 15 project in `frontend/` with TypeScript, App Router, Tailwind CSS
- [x] **T007** [P] Install frontend dependencies: next-auth, zod, @tanstack/react-query, swr
- [x] **T008** [P] Configure NextAuth.js in `frontend/src/app/api/auth/[...nextauth]/route.ts`
- [x] **T009** [P] Create environment variable template files: `backend/.env.example` and `frontend/.env.local.example`

### Testing Setup
- [x] **T010** [P] Configure pytest with async support in `backend/tests/conftest.py` (fixtures, test database)
- [x] **T011** [P] Configure Vitest for frontend testing in `frontend/vitest.config.ts`

---

## Phase 3.2: Tests First - Contract Tests (TDD) ⚠️ MUST COMPLETE BEFORE 3.3

**CRITICAL: These tests MUST be written and MUST FAIL before ANY implementation**

### Backend Contract Tests (Day 3)
- [x] **T012** [P] Contract test `GET /api/auth/google/login` in `backend/tests/contract/test_auth_google_login.py` (expect 302 redirect)
- [x] **T013** [P] Contract test `GET /api/auth/google/callback` in `backend/tests/contract/test_auth_google_callback.py` (expect session cookie + redirect)
- [x] **T014** [P] Contract test `POST /api/auth/xero/authorize` in `backend/tests/contract/test_auth_xero_authorize.py` (expect 302 redirect)
- [x] **T015** [P] Contract test `GET /api/auth/xero/callback` in `backend/tests/contract/test_auth_xero_callback.py` (expect 200 + connection data)
- [x] **T016** [P] Contract test `GET /api/auth/session` in `backend/tests/contract/test_auth_session.py` (expect session info or 401)
- [x] **T017** [P] Contract test `POST /api/auth/logout` in `backend/tests/contract/test_auth_logout.py` (expect 200 + cookie cleared)

### Integration Tests (Day 3)
- [x] **T018** [P] Integration test: Complete Google OAuth flow end-to-end in `backend/tests/integration/test_google_oauth_flow.py`
- [x] **T019** [P] Integration test: Complete Xero OAuth flow end-to-end in `backend/tests/integration/test_xero_oauth_flow.py`
- [x] **T020** [P] Integration test: Session validation and refresh in `backend/tests/integration/test_session_management.py`
- [x] **T021** [P] Integration test: Token encryption and decryption in `backend/tests/integration/test_token_encryption.py`
- [x] **T022** [P] Integration test: GDPR data export in `backend/tests/integration/test_gdpr_export.py`

**CHECKPOINT**: All tests written and failing. Commit before proceeding to implementation.

---

## Phase 3.3: Core Implementation - Backend (Days 4-7)

### Database Models (Day 4)
- [x] **T023** [P] Create `User` model in `backend/app/models/user.py` (SQLAlchemy model with all fields)
- [x] **T024** [P] Create `OAuthToken` model in `backend/app/models/oauth_token.py` (with encrypted fields)
- [x] **T025** [P] Create `Session` model in `backend/app/models/session.py` (with JWT token hash)
- [x] **T026** [P] Create `EncryptionKey` model in `backend/app/models/encryption_key.py` (per-user keys)
- [ ] **T027** Run Alembic migration to create tables: `alembic upgrade head`

### Pydantic Schemas (Day 4)
- [x] **T028** [P] Create user schemas in `backend/app/schemas/user.py` (UserCreate, UserResponse, UserUpdate)
- [x] **T029** [P] Create auth schemas in `backend/app/schemas/auth.py` (SessionInfo, XeroConnectionSuccess)
- [x] **T030** [P] Create token schemas in `backend/app/schemas/token.py` (TokenData, TokenRefresh)

### Core Services (Days 5-6)
- [x] **T031** [P] Implement encryption service in `backend/app/services/encryption_service.py` (AES-256-GCM encrypt/decrypt)
- [x] **T032** Create token service in `backend/app/services/token_service.py` (store, retrieve, refresh encrypted tokens)
  - Depends on: T031 (encryption service)
- [x] **T033** [P] Implement session service in `backend/app/services/session_service.py` (create, validate, extend, revoke sessions)
- [x] **T034** Create OAuth service in `backend/app/services/oauth_service.py` (Google OAuth flow, Xero OAuth flow)
  - Depends on: T032 (token service), T033 (session service)

### API Routes (Day 7)
- [ ] **T035** Implement Google OAuth endpoints in `backend/app/routers/auth.py`:
  - `GET /api/auth/google/login` - Initiate OAuth
  - `GET /api/auth/google/callback` - Handle callback
  - Depends on: T034 (OAuth service)
- [ ] **T036** Implement Xero OAuth endpoints in `backend/app/routers/auth.py`:
  - `POST /api/auth/xero/authorize` - Initiate OAuth
  - `GET /api/auth/xero/callback` - Handle callback
  - Depends on: T034 (OAuth service)
- [ ] **T037** Implement session endpoints in `backend/app/routers/session.py`:
  - `GET /api/auth/session` - Get current session
  - `POST /api/auth/logout` - Logout
  - Depends on: T033 (session service)

### Middleware (Day 7)
- [ ] **T038** [P] Implement auth middleware in `backend/app/middleware/auth_middleware.py` (session validation, JWT decode)
- [ ] **T039** [P] Implement CSRF middleware in `backend/app/middleware/csrf_middleware.py` (double-submit cookie pattern)

### Integration (Day 7)
- [ ] **T040** Wire up all routers in `backend/app/main.py` (CORS, middleware, routes)
- [ ] **T041** Test all contract tests pass: `pytest backend/tests/contract/ -v`
- [ ] **T042** Test all integration tests pass: `pytest backend/tests/integration/ -v`

**CHECKPOINT**: Backend implementation complete, all backend tests passing.

---

## Phase 3.4: Core Implementation - Frontend (Days 8-10)

### Auth Configuration (Day 8)
- [ ] **T043** Configure Google OAuth provider in `frontend/src/lib/auth.ts` (NextAuth.js config)
- [ ] **T044** Create custom Xero OAuth provider in `frontend/src/lib/xero-provider.ts` (OAuth 2.0 client)
- [ ] **T045** Create API client in `frontend/src/lib/api-client.ts` (Axios/Fetch wrapper with auth headers)

### Auth Components (Day 9)
- [ ] **T046** [P] Create `GoogleLoginButton` component in `frontend/src/components/auth/GoogleLoginButton.tsx`
- [ ] **T047** [P] Create `XeroConnectButton` component in `frontend/src/components/auth/XeroConnectButton.tsx`
- [ ] **T048** [P] Create `SessionProvider` component in `frontend/src/components/auth/SessionProvider.tsx` (React Context)

### Auth Pages (Day 9)
- [ ] **T049** Create login page in `frontend/src/app/auth/login/page.tsx` (Google login button)
- [ ] **T050** Create OAuth callback handler in `frontend/src/app/auth/callback/page.tsx` (Google callback)
- [ ] **T051** Create Xero callback handler in `frontend/src/app/auth/xero-callback/page.tsx` (Xero callback)

### Auth Hooks & Utils (Day 10)
- [ ] **T052** [P] Create `useSession` hook in `frontend/src/hooks/useSession.ts` (get session, logout)
- [ ] **T053** [P] Create `useXeroConnection` hook in `frontend/src/hooks/useXeroConnection.ts` (connect, disconnect, status)

### Root Layout (Day 10)
- [ ] **T054** Update root layout in `frontend/src/app/layout.tsx` (add SessionProvider)
- [ ] **T055** Create protected route middleware in `frontend/src/middleware.ts` (redirect if not authenticated)

### Frontend Tests (Day 10)
- [ ] **T056** [P] Component test for `GoogleLoginButton` in `frontend/tests/components/GoogleLoginButton.test.tsx`
- [ ] **T057** [P] Component test for `XeroConnectButton` in `frontend/tests/components/XeroConnectButton.test.tsx`
- [ ] **T058** [P] Integration test for auth flow in `frontend/tests/integration/auth-flow.test.ts` (Playwright)

**CHECKPOINT**: Frontend implementation complete, frontend tests passing.

---

## Phase 3.5: Security & Polish (Days 11-14)

### Security Hardening (Day 11)
- [ ] **T059** Implement rate limiting on auth endpoints in `backend/app/middleware/rate_limit.py` (10 requests/min per IP)
- [ ] **T060** Add input sanitization in `backend/app/utils/sanitize.py` (prevent SQL injection, XSS)
- [ ] **T061** Configure security headers in `backend/app/middleware/security_headers.py` (CSP, X-Frame-Options, etc.)

### Unit Tests (Days 11-12)
- [ ] **T062** [P] Unit test encryption service in `backend/tests/unit/test_encryption_service.py`
- [ ] **T063** [P] Unit test token service in `backend/tests/unit/test_token_service.py`
- [ ] **T064** [P] Unit test session service in `backend/tests/unit/test_session_service.py`
- [ ] **T065** [P] Unit test OAuth service in `backend/tests/unit/test_oauth_service.py`
- [ ] **T066** [P] Unit test Pydantic schemas in `backend/tests/unit/test_schemas.py`

### GDPR Compliance (Day 12)
- [ ] **T067** Implement data export endpoint in `backend/app/routers/user.py` (`GET /api/user/data-export`)
- [ ] **T068** Implement account deletion endpoint in `backend/app/routers/user.py` (`DELETE /api/user/account`)
- [ ] **T069** Create GDPR consent banner component in `frontend/src/components/auth/ConsentBanner.tsx`

### Documentation (Day 13)
- [ ] **T070** Create quickstart guide in `specs/oauth-authentication/quickstart.md` (setup, testing, deployment)
- [ ] **T071** Document API endpoints in `specs/oauth-authentication/contracts/auth-api.yaml` (OpenAPI spec)
- [ ] **T072** Create developer guide in `docs/oauth-authentication-guide.md` (architecture, flows, troubleshooting)

### Performance & Validation (Day 14)
- [ ] **T073** Performance test: Session validation < 100ms in `backend/tests/performance/test_session_perf.py`
- [ ] **T074** Performance test: OAuth flow < 3s in `backend/tests/performance/test_oauth_perf.py`
- [ ] **T075** Performance test: Token encryption < 10ms in `backend/tests/performance/test_encryption_perf.py`
- [ ] **T076** Security audit: Run OWASP ZAP scan on auth endpoints
- [ ] **T077** Run full test suite: `pytest backend/tests/ -v --cov=app --cov-report=html`
- [ ] **T078** Verify test coverage: 80%+ unit, 70%+ integration

### Final Integration (Day 14)
- [ ] **T079** Manual testing: Complete Google OAuth flow in browser
- [ ] **T080** Manual testing: Complete Xero OAuth flow in browser
- [ ] **T081** Manual testing: Session timeout and refresh
- [ ] **T082** Manual testing: GDPR data export and account deletion
- [ ] **T083** Code review and refactoring (remove duplication, improve clarity)
- [ ] **T084** Update `AGENTS.md` with OAuth authentication context

**CHECKPOINT**: Feature complete, all tests passing, ready for production.

---

## Dependencies

### Critical Path
```
Setup (T001-T011) 
  ↓
Contract Tests (T012-T017) [MUST FAIL]
  ↓
Integration Tests (T018-T022) [MUST FAIL]
  ↓
Models (T023-T027)
  ↓
Schemas (T028-T030) [P]
  ↓
Encryption Service (T031)
  ↓
Token Service (T032)
  ↓
Session Service (T033) [P]
  ↓
OAuth Service (T034)
  ↓
API Routes (T035-T037)
  ↓
Middleware (T038-T039) [P]
  ↓
Integration (T040-T042)
  ↓
Frontend (T043-T058)
  ↓
Security & Polish (T059-T084)
```

### Parallel Execution Groups

**Group 1 - Setup (Day 1)**:
- T001, T002, T003, T004, T006, T007, T008, T009, T010, T011
- All setup tasks can run in parallel

**Group 2 - Contract Tests (Day 3)**:
- T012, T013, T014, T015, T016, T017
- All contract tests can run in parallel

**Group 3 - Integration Tests (Day 3)**:
- T018, T019, T020, T021, T022
- All integration tests can run in parallel

**Group 4 - Models (Day 4)**:
- T023, T024, T025, T026
- All model creation can run in parallel

**Group 5 - Schemas (Day 4)**:
- T028, T029, T030
- All schema creation can run in parallel

**Group 6 - Frontend Components (Day 9)**:
- T046, T047, T048
- All component creation can run in parallel

**Group 7 - Frontend Tests (Day 10)**:
- T056, T057, T058
- All frontend tests can run in parallel

**Group 8 - Unit Tests (Days 11-12)**:
- T062, T063, T064, T065, T066
- All unit tests can run in parallel

---

## Parallel Example

### Launch Multiple Contract Tests
```bash
# Terminal 1
pytest backend/tests/contract/test_auth_google_login.py -v

# Terminal 2
pytest backend/tests/contract/test_auth_google_callback.py -v

# Terminal 3
pytest backend/tests/contract/test_auth_xero_authorize.py -v

# Or run all in parallel with pytest-xdist:
pytest backend/tests/contract/ -v -n auto
```

### Launch Multiple Model Tasks
```bash
# Have 4 developers work on different models simultaneously:
# Dev 1: backend/app/models/user.py
# Dev 2: backend/app/models/oauth_token.py
# Dev 3: backend/app/models/session.py
# Dev 4: backend/app/models/encryption_key.py
```

---

## Task Checklist Rules

### For Each Task:
1. ✅ **Verify Prerequisites**: Check that blocking tasks are complete
2. ✅ **Read Specification**: Review relevant section in spec.md
3. ✅ **TDD Approach**: For implementation tasks, ensure test exists and fails
4. ✅ **Write Code**: Implement minimal code to make test pass
5. ✅ **Run Tests**: Verify test passes and no regressions
6. ✅ **Refactor**: Clean up code, remove duplication
7. ✅ **Commit**: Commit with message format: `feat(auth): [Task ID] Task description`
8. ✅ **Update Checklist**: Mark task as complete

### TDD Red-Green-Refactor Cycle:
- **Red**: Write test, verify it fails
- **Green**: Write minimal code to pass test
- **Refactor**: Improve code quality without changing behavior

---

## Validation Checklist

### Pre-Implementation Validation
- [x] All contracts have corresponding tests (T012-T017)
- [x] All entities have model tasks (T023-T026)
- [x] All tests come before implementation (Phase 3.2 before 3.3)
- [x] Parallel tasks truly independent (different files)
- [x] Each task specifies exact file path
- [x] No task modifies same file as another [P] task

### Mid-Implementation Validation (Day 7)
- [ ] All contract tests passing
- [ ] All integration tests passing
- [ ] Backend API responds correctly
- [ ] Database schema created and populated
- [ ] OAuth flows working in Postman/curl

### Final Validation (Day 14)
- [ ] All 84 tasks completed
- [ ] Test coverage: 80%+ unit, 70%+ integration
- [ ] Performance targets met (< 3s OAuth, < 100ms session)
- [ ] Security audit passed (no critical vulnerabilities)
- [ ] Manual testing scenarios passed
- [ ] Documentation complete (quickstart, API docs, guide)
- [ ] Code reviewed and refactored

---

## Notes

### TDD Best Practices
- **Always write test first**: Resist urge to implement without failing test
- **Minimal implementation**: Don't over-engineer, make test pass first
- **Refactor with confidence**: Tests protect against regressions
- **Commit frequently**: After each green test

### OAuth Flow Testing
- Use OAuth playground for Google OAuth testing
- Use Xero sandbox environment for Xero OAuth testing
- Mock OAuth responses in unit tests
- Use real OAuth in integration tests (with test credentials)

### Common Pitfalls
- ❌ Implementing without failing test
- ❌ Running parallel tasks on same file
- ❌ Skipping contract tests
- ❌ Not testing edge cases (expired tokens, invalid credentials)
- ❌ Hardcoding secrets (use environment variables)

### Git Commit Strategy
```bash
# Each task gets its own commit
git add backend/tests/contract/test_auth_google_login.py
git commit -m "test(auth): T012 Contract test for Google OAuth login endpoint"

git add backend/app/services/encryption_service.py
git commit -m "feat(auth): T031 Implement AES-256-GCM encryption service"
```

---

## Progress Tracking

### Week 1 (Days 1-7): Backend Core
- **Day 1-2**: Setup (T001-T011) ✅
- **Day 3**: Tests (T012-T022) - All must fail ❌
- **Day 4**: Models & Schemas (T023-T030)
- **Day 5-6**: Services (T031-T034)
- **Day 7**: Routes & Integration (T035-T042)

### Week 2 (Days 8-14): Frontend & Polish
- **Day 8**: Frontend Config (T043-T045)
- **Day 9**: Frontend Components & Pages (T046-T051)
- **Day 10**: Frontend Hooks & Tests (T052-T058)
- **Day 11**: Security (T059-T061)
- **Day 12**: Unit Tests & GDPR (T062-T069)
- **Day 13**: Documentation (T070-T072)
- **Day 14**: Performance & Final Validation (T073-T084)

### Daily Checklist
- [ ] Run tests: `pytest -v`
- [ ] Check coverage: `pytest --cov`
- [ ] Lint code: `ruff check` (backend), `npm run lint` (frontend)
- [ ] Format code: `ruff format` (backend), `npm run format` (frontend)
- [ ] Review changes: `git diff`
- [ ] Commit progress: `git commit`

---

## Success Criteria

### Feature Complete When:
1. ✅ All 84 tasks completed
2. ✅ All tests passing (unit, integration, contract, performance)
3. ✅ Test coverage: 80%+ unit, 70%+ integration
4. ✅ Performance targets met
5. ✅ Security audit passed
6. ✅ Manual testing scenarios passed
7. ✅ Documentation complete
8. ✅ Code reviewed and approved

### Ready for Production When:
- Google OAuth working in production environment
- Xero OAuth working in production environment
- Sessions persisting and validating correctly
- Tokens encrypted and stored securely
- GDPR compliance verified (export, deletion)
- Load testing passed (100+ concurrent users)
- Security scan passed (no critical/high vulnerabilities)
- Monitoring and logging configured

---

**Total Tasks**: 84  
**Estimated Duration**: 14 days (2-3 weeks)  
**Parallel Opportunities**: 35 tasks marked [P]  
**Critical Path Tasks**: 49 sequential tasks  
**Test-First Tasks**: 17 tests (T012-T022, T056-T058, T062-T066)

**Next Step**: Begin with T001 (Create PostgreSQL database) ✅


