---
id: PHR-0001
title: Constitution Creation for Xero Chatbot Web App
stage: constitution
date: 2025-01-10T00:00:00Z
surface: cli
model: claude-3.7-sonnet
feature: foundation
branch: main
user: BILAL
command: /constitution
labels: [constitution, foundation, setup, architecture]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - path: docs/constitution.md
    status: created
    type: documentation
tests:
  - category: none
    status: n/a
---

## Prompt

/constitution Create an elegant & sophisticated Web App for Chatbot with minimal & latest nextjs, equipped with gemini-2.5-flash LLM, and have capability to integrate Xero_Accounts_MCP-Server for user interaction for CRUD Operations. Note that Xero Account Secrets & LLM API Keys (ID & Token) are stored in backend .env via user input from front-end while OAuth. Note that OpenAI Agentic SDK will be used to frame whole agentic framework & Flow, backed by FastAPI, UV environment

## Response snapshot

Created comprehensive constitution document defining:

### Architecture Overview
- **Frontend**: Next.js 15+ with App Router, TypeScript strict mode, minimal dependencies
- **Backend**: FastAPI with UV environment management, async-first design
- **AI Layer**: Gemini 2.5 Flash integrated via OpenAI Agentic SDK patterns
- **Integration**: Xero Accounts MCP Server for CRUD operations
- **Security**: OAuth 2.0 flow, environment variable management, encrypted token storage

### Core Principles Established

1. **Modern Stack Excellence**
   - Latest Next.js features (Server Components, Server Actions, React 19+)
   - Minimal dependencies with justified additions
   - TypeScript strict mode enforced

2. **Elegant & Sophisticated UI/UX**
   - Clean, minimal design with Shadcn/UI or Radix primitives
   - Mobile-first responsive approach
   - Dark mode support and WCAG 2.1 AA accessibility
   - Smooth animations and intuitive interfaces

3. **AI-First Architecture (NON-NEGOTIABLE)**
   - OpenAI Agentic SDK framework for all AI interactions
   - Gemini 2.5 Flash with streaming support
   - Xero MCP Server integration with strongly typed tools
   - Conversation context preservation and multi-turn dialogue
   - Structured tool calling and error recovery

4. **Security-First Development**
   - All secrets in backend `.env` only (Xero OAuth, LLM API keys)
   - OAuth 2.0 with PKCE for Xero authentication
   - Encrypted token storage at rest
   - API route protection with session-based authentication
   - Rate limiting and CSP headers

5. **Backend Excellence with FastAPI + UV**
   - Python 3.12+ with FastAPI 0.110+
   - UV for faster dependency management
   - Async-first with Pydantic V2 validation
   - RESTful + WebSocket endpoints
   - OpenAPI auto-documentation

6. **Test-First Development (NON-NEGOTIABLE)**
   - TDD mandate: Red-Green-Refactor cycle
   - 80%+ unit test coverage, 70%+ integration coverage
   - Vitest/Jest (frontend), Pytest (backend), Playwright (E2E)
   - Coverage gates block PRs if thresholds not met

7. **Performance Standards**
   - Core Web Vitals targets (LCP < 2.5s, FID < 100ms, CLS < 0.1)
   - Bundle size < 100KB gzipped
   - AI streaming: first token < 1s
   - Multi-layer caching strategy

8. **Observability & Monitoring**
   - Structured JSON logging with correlation IDs
   - Distributed tracing with OpenTelemetry
   - Error tracking with Sentry
   - User analytics and conversation metrics

### Technology Stack Defined

**Frontend:**
- Next.js 15+, TypeScript 5.4+, Tailwind CSS 4+
- Shadcn/UI or Radix Primitives
- React Hook Form + Zod validation
- Vitest + React Testing Library + Playwright

**Backend:**
- FastAPI 0.110+, Python 3.12+
- UV for dependency management
- Pydantic V2, AsyncIO + ASGI (Uvicorn)
- Pytest + pytest-asyncio

**AI & Integration:**
- Gemini 2.5 Flash (Google AI SDK)
- OpenAI Agentic SDK patterns
- Xero Accounts MCP Server
- Server-Sent Events (SSE) for streaming

**Infrastructure:**
- PostgreSQL 16+ with Prisma/SQLAlchemy
- Redis for sessions and caching
- Vercel (Frontend) + Docker/Railway (Backend)
- OpenTelemetry + Sentry + Vercel Analytics

### Key Patterns Established

**AI Agent Design:**
- Conversation context management with token limits
- Tool calling pattern with JSONSchema validation
- Xero operations via MCP with authentication validation
- Response streaming via SSE

**Authentication Flow:**
1. User initiates OAuth from frontend
2. Backend redirects to Xero authorization
3. Backend exchanges code for tokens
4. Backend encrypts and stores tokens
5. Session creation with secure cookies
6. Frontend stores no sensitive data

**Security Guidelines:**
- HTTPS only in production
- CSRF protection with double-submit cookie
- SQL injection prevention via ORMs
- XSS prevention with input sanitization
- Automated dependency and secret scanning

### Development Workflow Defined

1. **Feature Development:** Spec → Plan → Tasks → TDD Implementation
2. **Code Review:** Automated checks + peer review + coverage gates
3. **Git Strategy:** Feature branches, conventional commits, squash merge
4. **Environment Management:** Local `.env.local`, staging/production encrypted secrets

### Quality Gates Established

All must pass before merge:
- ✅ All tests passing (unit, integration, e2e)
- ✅ Coverage thresholds met (80% unit, 70% integration)
- ✅ No TypeScript errors
- ✅ No linting errors
- ✅ No security vulnerabilities
- ✅ Core Web Vitals within targets
- ✅ Bundle size under limits

### Governance Structure

- Constitution supersedes all practices
- Amendments require 75% approval + migration plan
- PHR auto-created after all work sessions
- ADR required for significant architectural decisions
- Quarterly audits for compliance verification

## Outcome

- ✅ Impact: Comprehensive project constitution created defining architecture, principles, standards, and governance for Xero Chatbot Web App
- 🧪 Tests: No tests required for documentation
- 📁 Files: Created `docs/constitution.md` (16KB), established `docs/prompts/` and `docs/adr/` directories
- 🔁 Next prompts: `/specify <feature>` to define first feature (e.g., "User Authentication with OAuth", "Chat Interface", "Xero Integration")
- 🧠 Reflection: Constitution provides solid foundation for sophisticated, secure, and maintainable chatbot application. Strong emphasis on AI-first architecture, security, testing, and performance. Ready to proceed with feature specification and implementation following Spec-Driven Development methodology.
