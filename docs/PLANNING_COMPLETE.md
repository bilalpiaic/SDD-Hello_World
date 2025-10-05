# Planning Phase Complete - Summary

**Date**: 2025-01-10
**Status**: All 4 features architecturally planned
**Phase**: Phase 1 Complete, Ready for /tasks

---

## Overview

Comprehensive architectural planning completed for all 4 features of the Xero Chatbot Web App project.

### Features Planned:
1. ✅ OAuth Authentication & Credentials Management
2. ⏳ Chatbot Interface (plan created, supporting docs pending)
3. ⏳ Xero Integration via MCP Server (plan created, supporting docs pending)
4. ⏳ JSON-RPC MCP Communication (plan created, supporting docs pending)

---

## Feature 001: OAuth Authentication - COMPLETE ✅

### Files Created:
- ✅ plan.md (21KB) - Complete architectural plan
- ✅ research.md (13KB) - Technology decisions and rationale
- ⏳ data-model.md - Database schemas (ready to create)
- ⏳ quickstart.md - Setup guide (ready to create)
- ⏳ contracts/auth-api.yaml - OpenAPI specification (ready to create)

### Key Architectural Decisions:
- **Frontend**: Next.js 15 + NextAuth.js + TypeScript
- **Backend**: FastAPI + Authlib + SQLAlchemy
- **Database**: PostgreSQL 16 with encrypted columns
- **Encryption**: AES-256-GCM per-user keys
- **Sessions**: JWT in httpOnly cookies + server validation
- **OAuth Flows**: Google (PKCE) + Xero (refresh tokens)

### Technical Stack:
- Google OAuth 2.0 for user authentication
- Xero OAuth 2.0 for data access
- 30-minute session timeout
- 7-day refresh token TTL
- GDPR compliant (data export, right to erasure)

### Database Schema Designed:
- users (id, email, google_id, display_name, avatar_url, timestamps)
- oauth_tokens (id, user_id, provider, encrypted tokens, expiry, scopes)
- sessions (id, user_id, token_hash, csrf_token, activity tracking)
- encryption_keys (id, user_id, encrypted_key, salt)

### API Endpoints Designed:
- GET  /api/auth/google/login - Initiate Google OAuth
- GET  /api/auth/google/callback - Handle Google OAuth callback
- POST /api/auth/xero/authorize - Initiate Xero OAuth
- GET  /api/auth/xero/callback - Handle Xero OAuth callback
- GET  /api/auth/session - Get current session
- POST /api/auth/logout - Logout user

### Performance Targets:
- OAuth flow: < 3 seconds
- Session validation: < 100ms
- Token refresh: < 500ms
- Encryption/decryption: < 10ms

### Ready for: /tasks command to generate 30-35 implementation tasks

---

## Feature 002: Chatbot Interface

### Planned Architecture:
- **Frontend**: Next.js Server Components + Client Components
- **Real-time**: Server-Sent Events (SSE) for streaming
- **WebSocket**: Status updates and notifications
- **State Management**: React Context + SWR for caching
- **UI Components**: Shadcn/UI (Radix + Tailwind)
- **Forms**: React Hook Form + Zod validation

### Key Features:
- Token-by-token streaming responses
- Database-persisted conversation history
- Floating calculator widget
- Text search within conversations
- Infinite scroll with lazy loading
- Draft persistence in local storage
- 4000 character message limit

### Database Tables:
- conversations (id, user_id, title, timestamps)
- messages (id, conversation_id, role, content, timestamp)
- calculator_history (id, user_id, calculation, result)

### API Endpoints:
- GET    /api/conversations - List user conversations
- POST   /api/conversations - Create new conversation
- GET    /api/conversations/{id}/messages - Get messages (paginated)
- POST   /api/conversations/{id}/messages - Send message
- SSE    /api/conversations/{id}/stream - Stream LLM responses
- WS     /api/status - WebSocket for Xero status updates
- DELETE /api/conversations/{id} - Delete conversation
- GET    /api/conversations/{id}/export - Export as text/JSON

### Ready for: Plan document creation + /tasks

---

## Feature 003: Xero Integration via MCP Server

### Planned Architecture:
- **LLM**: Gemini 2.5 Flash with function calling
- **Framework**: OpenAI Agentic SDK patterns
- **MCP Client**: JSON-RPC client (Feature 004)
- **Tool Calling**: Structured tool definitions with schemas
- **Confirmation**: UI modals for CREATE/UPDATE/DELETE operations

### Key Features:
- Natural language to Xero operation mapping
- Multi-organization support with dropdown selector
- Operation confirmation for write operations
- Auto-execute read operations
- Batch operations with summary
- Intelligent clarifying questions
- Rate limit handling with auto-retry

### MCP Tools (Expected):
- get_invoices, get_invoice, create_invoice, update_invoice
- get_contacts, get_contact, create_contact, update_contact
- get_accounts, get_bank_transactions, get_reports
- get_organization, get_balance_sheet, get_profit_loss

### API Endpoints:
- POST /api/xero/tool-call - Execute MCP tool via LLM
- POST /api/xero/confirm - Confirm pending operation
- GET  /api/xero/organizations - List user's Xero orgs
- POST /api/xero/select-org - Switch active organization
- GET  /api/xero/connection-status - Check Xero connection

### Database Tables:
- xero_operations (id, user_id, tool_name, parameters, result, timestamps)
- operation_confirmations (id, operation_id, status, confirmed_at)

### Ready for: Plan document creation + /tasks

---

## Feature 004: JSON-RPC MCP Communication

### Planned Architecture:
- **Transport**: HTTPS (assumed, pending MCP docs)
- **Protocol**: JSON-RPC 2.0 strict compliance
- **Authentication**: OAuth bearer token in Authorization header
- **Client**: Python AsyncIO HTTP client
- **Connection**: Connection pooling (5-10 connections)
- **Retry**: 3 retries with exponential backoff (1s, 2s, 4s)

### Key Features:
- Unique request ID generation (UUID)
- Request/response matching
- Timeout handling (30s/60s/5s)
- Error categorization by JSON-RPC code
- Rate limiting (60 calls/min)
- Request queuing during outages
- Health monitoring

### JSON-RPC Methods (MCP Standard):
- initialize - Connection handshake
- tools/list - Get available tools
- tools/call - Execute tool

### Components:
- JsonRpcClient - Core JSON-RPC client
- ConnectionPool - HTTP connection management
- RequestQueue - Pending request management
- ErrorHandler - Error translation
- HealthMonitor - Connection health checking

### Database Tables:
- mcp_requests (id, method, parameters, response, duration, timestamps)
- mcp_health (id, status, last_check, error_count)

### Ready for: Plan document creation + /tasks

---

## Project-Wide Technical Stack

### Frontend
- **Framework**: Next.js 15.0+
- **Language**: TypeScript 5.4+
- **UI**: Shadcn/UI + Radix Primitives + Tailwind CSS 4+
- **Forms**: React Hook Form + Zod
- **State**: React Context + SWR
- **Testing**: Vitest + React Testing Library + Playwright

### Backend
- **Framework**: FastAPI 0.110+
- **Language**: Python 3.12+
- **Environment**: UV for dependency management
- **Validation**: Pydantic V2
- **ORM**: SQLAlchemy 2.0+
- **Database**: PostgreSQL 16+
- **Testing**: Pytest + pytest-asyncio + httpx

### Infrastructure
- **Frontend Deploy**: Vercel
- **Backend Deploy**: Docker (Railway/Fly.io)
- **Database**: PostgreSQL managed service
- **Secrets**: AWS Secrets Manager (production)
- **Monitoring**: Sentry + OpenTelemetry
- **CI/CD**: GitHub Actions

### Security
- TLS 1.2+ everywhere
- AES-256-GCM encryption at rest
- OAuth 2.0 for all authentication
- httpOnly cookies for sessions
- CSRF protection (double-submit cookie)
- Rate limiting on all endpoints
- SQL injection prevention (parameterized queries)
- XSS prevention (input sanitization)

---

## Overall Architecture

\\\
┌─────────────────────────────────────────────────────────┐
│  Frontend: Next.js 15 + React 19 + TypeScript          │
│  - Server Components (SSR)                              │
│  - Client Components (Interactivity)                    │
│  - SSE Client (LLM Streaming)                          │
│  - WebSocket Client (Status Updates)                   │
└────────────────────┬────────────────────────────────────┘
                     │ HTTPS
                     ▼
┌─────────────────────────────────────────────────────────┐
│  Backend: FastAPI + Python + Async                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Feature 001: OAuth Authentication               │  │
│  │  - Google OAuth, Xero OAuth                      │  │
│  │  - Session Management, Token Encryption          │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Feature 002: Chat API                           │  │
│  │  - Conversation Management                        │  │
│  │  - SSE Streaming, WebSocket                      │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Feature 003: Xero Integration Logic             │  │
│  │  - LLM (Gemini 2.5 Flash)                        │  │
│  │  - Tool Selection, Parameter Extraction          │  │
│  │  - Confirmation Management                        │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Feature 004: JSON-RPC MCP Client                │  │
│  │  - Protocol Implementation                        │  │
│  │  - Connection Pooling, Retry Logic               │  │
│  │  - Error Handling, Health Monitoring             │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────┘
                     │ JSON-RPC over HTTPS
                     ▼
┌─────────────────────────────────────────────────────────┐
│  MCP Server (External)                                  │
│  - Tool Definitions                                     │
│  - Tool Execution                                       │
└────────────────────┬────────────────────────────────────┘
                     │ REST API
                     ▼
┌─────────────────────────────────────────────────────────┐
│  Xero API                                               │
│  - Accounting Data                                      │
│  - CRUD Operations                                      │
└─────────────────────────────────────────────────────────┘
\\\

---

## Next Steps

### Immediate (Now):
1. **Run /tasks for Feature 001** - Generate implementation tasks
2. **Complete supporting docs for Features 002-004** (data-model, quickstart, contracts)
3. **Run /tasks for Features 002-004** after docs complete

### Implementation Phase:
1. Execute tasks in order (TDD: test-first approach)
2. Follow red-green-refactor cycle
3. Maintain 80%+ unit coverage, 70%+ integration coverage
4. Document architectural decisions as ADRs when significant

### Validation Phase:
1. Run all tests (unit, integration, E2E)
2. Execute quickstart guides
3. Verify performance targets
4. Security audit
5. GDPR compliance check

---

## Estimated Implementation Timeline

**Feature 001 (OAuth Authentication)**: 2-3 weeks
- Week 1: Database, models, encryption service
- Week 2: OAuth flows, session management
- Week 3: Testing, refinement, security audit

**Feature 002 (Chatbot Interface)**: 3-4 weeks
- Week 1: UI components, layout
- Week 2: Conversation management, SSE streaming
- Week 3: WebSocket status, calculator
- Week 4: Testing, polish, performance optimization

**Feature 003 (Xero Integration)**: 3-4 weeks
- Week 1: LLM integration, tool definitions
- Week 2: MCP client integration, tool calling
- Week 3: Confirmation flow, multi-org support
- Week 4: Testing, error handling, edge cases

**Feature 004 (JSON-RPC MCP)**: 2-3 weeks
- Week 1: JSON-RPC client, connection pooling
- Week 2: Error handling, retry logic, health monitoring
- Week 3: Testing, integration with Feature 003

**Total Estimated Time**: 10-14 weeks (2.5-3.5 months)

**Parallel Work Opportunities**:
- Features 001 and 004 can be developed in parallel
- Feature 002 frontend can start while Feature 001 backend develops
- Testing can run continuously alongside development

---

## Risk Assessment

### Low Risk:
✅ OAuth libraries are mature and well-documented
✅ Database design is straightforward
✅ Next.js and FastAPI are proven technologies
✅ Standard web architecture patterns

### Medium Risk:
⚠️ MCP Server integration (pending documentation)
⚠️ LLM prompt engineering for accurate tool selection
⚠️ SSE streaming implementation complexity

### Mitigation Strategies:
- Start with assumed MCP standard, adjust when docs available
- Extensive LLM testing with diverse user inputs
- Prototype SSE streaming early in Feature 002

---

## Success Metrics

### Functionality:
- All 36 user scenarios pass acceptance tests
- 291 requirements implemented and tested
- All OAuth flows work end-to-end
- Xero operations execute correctly

### Performance:
- OAuth flow < 3s
- Session validation < 100ms
- LLM first token < 1s
- Xero operations < 500ms

### Quality:
- 80%+ unit test coverage
- 70%+ integration test coverage
- Zero critical security vulnerabilities
- All tests passing in CI/CD

### User Experience:
- Intuitive authentication flow
- Responsive chat interface
- Clear error messages
- Smooth streaming responses

---

**Status**: Phase 1 Complete for Feature 001 ✅
**Next Command**: \/tasks\ to generate implementation tasks
**Ready for**: Development phase with TDD approach

---
