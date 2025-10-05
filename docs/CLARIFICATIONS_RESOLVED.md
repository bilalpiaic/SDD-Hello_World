# Clarifications Resolved - Summary

**Date**: 2025-01-10
**Status**: All recommendations accepted

## Overview

All 4 feature specifications have been updated with resolved clarifications based on recommended best practices aligned with the project constitution.

---

## Feature 001: OAuth Authentication & Credentials Management

### Critical Decisions
✅ **Google OAuth 2.0** - Sign in with Google button (no password needed)
✅ **Xero OAuth 2.0** - Standard authorization flow (no manual tokens)
✅ **No Additional Password** - Google handles authentication completely

### Key Decisions
- One Gmail = One profile (1:1 mapping)
- 30-minute session timeout
- 7-day remember me (refresh token)
- Automatic credential validation on use
- GDPR compliance

**Impact**: Simplified, secure authentication with industry-standard OAuth flows.

---

## Feature 002: Chatbot Interface

### Critical Decisions
✅ **Streaming Responses** - Token-by-token display (like ChatGPT)
✅ **Database Persistence** - Conversation history saved across sessions
✅ **Status Popup** - Shows details with reconnect option
✅ **Floating Calculator** - Popup with insert-to-chat button

### Key Decisions
- Basic calculator (arithmetic + %)
- Clear all + export (text/JSON)
- Text search within conversation
- Shift+Enter = new line, Enter = send
- Draft saved in local storage
- Infinite scroll with lazy loading
- Relative timestamps (<24h), absolute for older
- SSE for streaming, WebSocket for status
- 4000 character limit
- No file attachments (v1)

**Impact**: Modern chat UX with all essential features for productive accounting conversations.

---

## Feature 003: Xero Integration via MCP Server

### Critical Decisions
✅ **Cross-session Persistence** - OAuth refresh tokens
✅ **Operation Confirmation** - Confirm CREATE/UPDATE/DELETE, auto READ
✅ **Multi-organization Support** - Selection prompt on connection
⚠️ **Tool Inventory** - Pending MCP Server documentation

### Key Decisions
- Automatic token refresh
- Batch operations with confirmation
- CREATE/UPDATE: contacts & invoices only
- Backend-only audit log
- Locale-based date formats
- Summary-first pagination
- Ask clarifying questions
- Org switching dropdown
- Natural language help
- Auto-retry on rate limits
- GDPR + Xero API compliance

**Impact**: Safe, flexible Xero operations with multi-business support.

---

## Feature 004: Secure JSON-RPC MCP Communication

### Critical Decisions
✅ **OAuth Bearer Token** - In Authorization header
✅ **Timeouts** - 30s standard, 60s complex, 5s health
⚠️ **HTTPS Transport** - Assumed, pending MCP docs
⚠️ **Standard MCP Methods** - initialize/tools/list/call, pending docs

### Key Decisions
- No batch requests (v1)
- No notifications (v1)
- 10MB payload limit
- 50 concurrent requests
- TLS 1.2+ required
- 60 calls/min rate limit
- 3 retries, exponential backoff
- In-memory queue only
- Connection pooling (5-10)
- No streaming (v1)
- Strict validation

**Impact**: Secure, reliable protocol layer with proper error handling and monitoring.

---

## Remaining Actions

### MCP Server Documentation Needed
- Transport layer confirmation (likely HTTPS)
- Exact method list with parameters
- Tool inventory with schemas
- Connection examples

### Ready to Proceed
- Feature 001: ✅ Ready for /plan
- Feature 002: ✅ Ready for /plan
- Feature 003: ⚠️ Ready for /plan (tool details during implementation)
- Feature 004: ⚠️ Ready for /plan (transport confirmation during implementation)

---

## Summary Statistics

**Total Clarifications Resolved**: 44
- Feature 001: 9 resolved
- Feature 002: 14 resolved
- Feature 003: 11 resolved
- Feature 004: 10 resolved

**Status Changes**:
- All features moved from "Draft" to "Ready for Planning"
- 2 items pending MCP Server documentation (non-blocking for planning)

---

**Next Command**: Run /plan for each feature to design technical architecture.
