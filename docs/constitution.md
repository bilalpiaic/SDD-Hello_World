# Xero Chatbot Web App Constitution

## Core Principles

### I. Modern Stack Excellence
**Next.js 15+ with App Router**: Leverage latest Next.js features including Server Components, Server Actions, and React 19+ for optimal performance and developer experience. Minimize client-side JavaScript, maximize server-side rendering.

**Minimal Dependencies**: Keep dependencies lean and purposeful. Every package must justify its inclusion with clear value proposition. Prefer native Web APIs and built-in Next.js features over third-party libraries.

**TypeScript Strict Mode**: Full type safety with strict TypeScript configuration. No `any` types except where absolutely necessary with documented justification.

### II. Elegant & Sophisticated UI/UX
**Design Philosophy**: Clean, minimal, and intuitive interfaces following modern design principles (Shadcn/UI or Radix primitives with Tailwind CSS). Focus on user experience with smooth animations, responsive layouts, and accessible components.

**Responsive First**: Mobile-first approach with seamless desktop scaling. All interactions must work flawlessly across devices.

**Dark Mode Support**: System-preference aware with manual toggle. Consistent theming across all components.

**Accessibility**: WCAG 2.1 AA compliance minimum. Keyboard navigation, screen reader support, and proper ARIA labels required.

### III. AI-First Architecture (NON-NEGOTIABLE)
**OpenAI Agentic SDK Framework**: All AI interactions follow OpenAI's agentic patterns with structured tool calling, message history management, and streaming responses.

**Gemini 2.5 Flash Integration**: Primary LLM for conversational intelligence. Implement with streaming support, error recovery, and rate limit handling.

**Xero MCP Server Integration**: CRUD operations via Model Context Protocol (MCP) server architecture. Tool definitions must be strongly typed and validated.

**Agent Flow Design**:
- User intent recognition → Tool selection → Parameter validation → Action execution → Response formatting
- Conversation context preservation across sessions
- Multi-turn dialogue support with memory management
- Error handling with graceful degradation

### IV. Security-First Development
**Environment Variable Management**: All secrets (Xero OAuth credentials, LLM API keys, tokens) stored in backend `.env` files only. Never exposed to frontend.

**OAuth 2.0 Flow**: Secure Xero authentication via OAuth 2.0 with PKCE. Store refresh tokens encrypted at rest.

**Frontend Input Validation**: All user inputs validated on frontend AND backend. Sanitize before processing.

**API Route Protection**: Next.js API routes protected with middleware. Session-based authentication with secure cookies (httpOnly, secure, sameSite).

**Rate Limiting**: Implement rate limiting on all API endpoints to prevent abuse.

**Content Security Policy**: Strict CSP headers configured in Next.js middleware.

### V. Backend Excellence with FastAPI + UV
**FastAPI Framework**: Python backend for AI orchestration and Xero MCP server communication. Async-first with Pydantic models for validation.

**UV Environment**: Use UV for Python dependency management (faster than pip/poetry). Clean virtual environments with locked dependencies.

**API Design**: RESTful + WebSocket endpoints. OpenAPI documentation auto-generated. Versioned APIs (/api/v1/).

**CORS Configuration**: Proper CORS setup for Next.js frontend communication.

**Error Handling**: Structured error responses with appropriate HTTP status codes. Detailed logging without exposing internals to client.

### VI. Test-First Development (NON-NEGOTIABLE)
**TDD Mandate**: Tests written BEFORE implementation. Red-Green-Refactor cycle strictly enforced.

**Test Categories**:
- **Unit Tests**: All utility functions, hooks, components (80%+ coverage)
- **Integration Tests**: API routes, AI agent flows, Xero MCP operations (70%+ coverage)
- **E2E Tests**: Critical user journeys (Playwright/Cypress)
- **Type Tests**: TypeScript compilation as test gate

**Testing Tools**:
- Frontend: Vitest/Jest + React Testing Library
- Backend: Pytest with async support
- E2E: Playwright
- API: Supertest or httpx

**Coverage Gates**: Pull requests blocked if coverage drops below thresholds.

### VII. Performance Standards
**Core Web Vitals**: 
- LCP < 2.5s
- FID < 100ms
- CLS < 0.1
- TTFB < 800ms

**Bundle Size**: Initial JS bundle < 100KB gzipped. Code splitting and lazy loading required for routes.

**API Response Times**:
- Simple queries: < 200ms
- AI responses (streaming): First token < 1s
- Xero operations: < 500ms

**Database Queries**: N+1 query prevention. Use connection pooling. Index optimization mandatory.

**Caching Strategy**: Implement at multiple layers (CDN, Next.js ISR, API caching, database query caching).

### VIII. Observability & Monitoring
**Structured Logging**: JSON logs with correlation IDs. Log levels (debug, info, warn, error) used appropriately.

**Tracing**: Distributed tracing for AI agent flows and Xero operations. OpenTelemetry compatible.

**Metrics**: Track key metrics (API latency, error rates, LLM token usage, Xero API calls).

**Error Tracking**: Sentry or similar for production error monitoring. Source maps configured.

**Analytics**: User interaction tracking (privacy-respecting). Conversation analytics for AI improvement.

## Technology Stack

### Frontend
- **Framework**: Next.js 15+ (App Router, Server Components)
- **Language**: TypeScript 5.4+ (strict mode)
- **Styling**: Tailwind CSS 4+ with CSS variables
- **UI Components**: Shadcn/UI or Radix Primitives
- **State Management**: React Context + Server State (React Query/SWR for caching)
- **Forms**: React Hook Form + Zod validation
- **Testing**: Vitest + React Testing Library + Playwright

### Backend
- **Framework**: FastAPI 0.110+
- **Language**: Python 3.12+
- **Environment**: UV for dependency management
- **Validation**: Pydantic V2
- **Async**: AsyncIO + ASGI (Uvicorn)
- **Testing**: Pytest + pytest-asyncio + httpx

### AI & Integration
- **LLM**: Gemini 2.5 Flash (Google AI SDK)
- **Agent Framework**: OpenAI Agentic SDK patterns
- **MCP Server**: Xero Accounts MCP Server (CRUD operations)
- **Streaming**: Server-Sent Events (SSE) for LLM responses
- **Message Format**: OpenAI-compatible message structure

### Infrastructure
- **Database**: PostgreSQL 16+ with Prisma ORM (or SQLAlchemy for Python)
- **Session Store**: Redis for sessions and caching
- **File Storage**: S3-compatible object storage (if needed)
- **Deployment**: Vercel (Frontend) + Docker/Railway (Backend)
- **Monitoring**: OpenTelemetry + Sentry + Vercel Analytics

## Development Workflow

### Feature Development Process
1. **Specification**: Write feature spec in `specs/<feature>/spec.md`
2. **Architecture Planning**: Create technical plan in `specs/<feature>/plan.md`
3. **Task Breakdown**: Generate testable tasks in `specs/<feature>/tasks.md`
4. **TDD Implementation**: 
   - Write test (Red)
   - Implement minimal code to pass (Green)
   - Refactor for quality (Refactor)
   - Repeat for each task

### Code Review Requirements
- **Automated Checks**: All tests pass, linting clean, type checking passes
- **Coverage**: Meets minimum coverage thresholds
- **Performance**: No regression in Core Web Vitals
- **Security**: No new vulnerabilities (dependabot, npm audit)
- **Documentation**: Updated if public API changes
- **Peer Review**: At least one approval from team member

### Git Strategy
- **Branching**: Feature branches from `main` (`feature/`, `fix/`, `refactor/`)
- **Commits**: Conventional commits format (`feat:`, `fix:`, `docs:`, etc.)
- **PR Size**: Small, focused PRs (< 500 lines preferred)
- **Merge Strategy**: Squash and merge to main

### Environment Management
- **Development**: Local `.env.local` (never committed)
- **Staging**: Environment variables in hosting platform
- **Production**: Encrypted secrets in secure vault
- **Rotation**: API keys rotated quarterly, audit logs maintained

## Code Quality Standards

### TypeScript/JavaScript
- **Formatting**: Prettier with 2-space indentation
- **Linting**: ESLint with strict rules (no-unused-vars, no-console in production)
- **Naming**: camelCase for variables/functions, PascalCase for components/classes
- **File Structure**: Colocation of tests and components
- **Exports**: Named exports preferred over default (except page/layout components)

### Python
- **Formatting**: Black with line length 100
- **Linting**: Ruff (replaces Flake8 + isort)
- **Type Hints**: Required for all function signatures
- **Naming**: snake_case for functions/variables, PascalCase for classes
- **Docstrings**: Google-style for all public functions

### Component Guidelines
- **Server Components**: Default choice, use Client Components only when needed (interactivity)
- **Props**: Destructure props, use TypeScript interfaces
- **Size**: Components < 200 lines, extract if larger
- **Reusability**: DRY principle, extract common patterns
- **Composition**: Prefer composition over inheritance

## Security Guidelines

### Authentication Flow
1. User initiates OAuth flow from frontend
2. Backend redirects to Xero authorization
3. Xero redirects back with code
4. Backend exchanges code for tokens
5. Backend encrypts and stores tokens in database
6. Backend creates session, returns secure cookie
7. Frontend stores no sensitive data

### API Security
- **HTTPS Only**: Enforce in production via middleware
- **CSRF Protection**: Double-submit cookie pattern
- **SQL Injection**: Use parameterized queries only (Prisma/SQLAlchemy)
- **XSS Prevention**: Sanitize user input, escape output
- **Dependency Scanning**: Automated via GitHub Dependabot
- **Secret Scanning**: Pre-commit hooks to prevent secret commits

### Data Privacy
- **PII Handling**: Minimal collection, encrypted at rest
- **Logging**: Never log sensitive data (tokens, passwords, PII)
- **Audit Trail**: Log all Xero operations for compliance
- **Data Retention**: Clear policies, automated cleanup
- **GDPR Compliance**: Right to erasure, data export capabilities

## AI Agent Design Patterns

### Conversation Management
- **Context Window**: Manage token limits, summarize old messages
- **Memory**: Store important context in structured format
- **Personality**: Consistent tone and behavior aligned with brand
- **Error Recovery**: Graceful handling of LLM failures

### Tool Calling Pattern
```typescript
// Example structure
interface Tool {
  name: string;
  description: string;
  parameters: JSONSchema;
  execute: (params: unknown) => Promise<ToolResult>;
}
```

### Xero Operations Via MCP
- **Authentication**: Validate session before each operation
- **Validation**: Validate all parameters before MCP server call
- **Error Handling**: Translate Xero API errors to user-friendly messages
- **Caching**: Cache organization details, chart of accounts (TTL: 1 hour)
- **Rate Limiting**: Respect Xero API limits (60 calls/minute)

### Response Streaming
- **Protocol**: Server-Sent Events (SSE) for streaming LLM responses
- **Format**: JSON chunks with delta tokens
- **Error Handling**: Send error events, allow client reconnection
- **Completion**: Final event with full response and metadata

## Performance Optimization

### Frontend Optimization
- **Image Optimization**: Next.js Image component with WebP/AVIF
- **Font Optimization**: next/font with variable fonts
- **Code Splitting**: Dynamic imports for heavy components
- **Prefetching**: Strategic prefetching of likely next routes
- **Memoization**: React.memo, useMemo, useCallback where beneficial

### Backend Optimization
- **Connection Pooling**: Database connection pool (min 5, max 20)
- **Query Optimization**: Explain analyze all queries, add indexes
- **Caching**: Redis for sessions, frequently accessed data
- **Async Processing**: Background jobs for non-critical operations
- **Batching**: Batch multiple Xero operations when possible

### AI Optimization
- **Prompt Caching**: Cache common prompt prefixes (Gemini supports this)
- **Response Streaming**: Always stream to reduce perceived latency
- **Token Management**: Optimize prompts to reduce token usage
- **Fallback Strategy**: Fallback to cached responses if LLM unavailable

## Deployment Strategy

### Continuous Integration
- **PR Checks**: Tests, linting, type checking, build verification
- **Preview Deployments**: Automatic preview for each PR (Vercel)
- **Security Scanning**: Snyk or similar in CI pipeline
- **Performance Testing**: Lighthouse CI on preview deployments

### Continuous Deployment
- **Staging**: Auto-deploy main branch to staging
- **Production**: Manual approval after staging verification
- **Rollback**: One-click rollback capability
- **Feature Flags**: LaunchDarkly or similar for gradual rollouts
- **Health Checks**: Automated health checks post-deployment

### Monitoring & Alerting
- **Uptime**: 99.9% target with status page
- **Alerts**: PagerDuty/Slack for critical errors
- **Dashboards**: Real-time metrics (Vercel, Grafana)
- **Logs**: Centralized logging with search (Datadog, Logtail)

## Governance

### Constitution Authority
This constitution supersedes all other development practices and guidelines. All team members must be familiar with and adhere to these principles.

### Amendment Process
1. Propose amendment with rationale and impact analysis
2. Team review and discussion
3. 75% approval required
4. Update version and amendment date
5. Communicate changes to all stakeholders
6. Migration plan if breaking changes

### Compliance Verification
- **Code Reviews**: Verify adherence to constitution principles
- **Automated Checks**: CI pipeline enforces testable requirements
- **Quarterly Audits**: Review codebase for constitutional compliance
- **Knowledge Sharing**: Regular team sessions on constitution updates

### Exception Handling
- **Temporary Exceptions**: Must be documented with justification and remediation plan
- **Technical Debt**: Track in issues with "tech-debt" label
- **Complexity Justification**: Complex solutions require ADR (Architecture Decision Record)

### Documentation Requirements
- **PHR (Prompt History Records)**: Automatically created after all work sessions
- **ADR (Architecture Decision Records)**: Created for significant architectural decisions
- **API Documentation**: OpenAPI specs for all endpoints
- **User Documentation**: Maintained in `/docs` directory

---

**Version**: 1.0.0  
**Ratified**: 2025-01-10  
**Last Amended**: 2025-01-10  
**Next Review**: 2025-04-10 (Quarterly)

---

## Quick Reference

### Development Commands
```bash
# Frontend (Next.js)
npm run dev          # Development server
npm run build        # Production build
npm run test         # Run tests
npm run lint         # Lint code
npm run type-check   # TypeScript check

# Backend (FastAPI + UV)
uv venv              # Create virtual environment
source .venv/bin/activate  # Activate (Unix)
.venv\Scripts\activate     # Activate (Windows)
uv pip install -r requirements.txt
uvicorn main:app --reload  # Development server
pytest               # Run tests
ruff check .         # Lint code
```

### Quality Gates (All Must Pass)
✅ All tests passing (unit, integration, e2e)  
✅ Coverage thresholds met (80% unit, 70% integration)  
✅ No TypeScript errors  
✅ No linting errors  
✅ No security vulnerabilities  
✅ Core Web Vitals within targets  
✅ Bundle size under limits  

### Critical Files
- `/docs/constitution.md` - This file
- `/docs/adr/*.md` - Architecture decisions
- `/docs/prompts/*.md` - Development history
- `/.env.example` - Environment variable template
- `/specs/*/` - Feature specifications and plans
