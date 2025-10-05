# Architecture Decisions Explained

**Project**: Xero Chatbot Web App  
**Date**: 2025-01-10  
**Status**: All Critical Decisions Resolved

This document explains each decision made during the clarification phase and the rationale behind them.

---

## Feature 001: OAuth Authentication & Credentials Management

### 🔐 Authentication Architecture

#### Decision 1: Google OAuth 2.0 (instead of email/password)
**What**: Users sign in with their Google account via "Sign in with Google" button  
**Why**: 
- ✅ **More Secure**: No password storage, reduces attack surface
- ✅ **Better UX**: One-click authentication, no password to remember
- ✅ **Industry Standard**: Trusted by users, familiar flow
- ✅ **Automatic Updates**: Google handles security patches
- ✅ **MFA Support**: Google's 2FA automatically applies

**Impact**: 
- Frontend: Implement Google OAuth button
- Backend: Handle OAuth callback, validate Google JWT tokens
- No password fields, no password reset flows needed

---

#### Decision 2: Remove Password Requirement
**What**: No additional password field needed  
**Why**: 
- ✅ **Redundant**: Google OAuth handles authentication
- ✅ **Simpler UX**: One less field to fill
- ✅ **Less Code**: No password hashing, validation, reset logic
- ✅ **Fewer Security Risks**: No password storage vulnerabilities

**Impact**: Simplified authentication flow, reduced development effort

---

#### Decision 3: Xero OAuth 2.0 (instead of manual tokens)
**What**: Users authorize app via standard Xero OAuth flow  
**Why**: 
- ✅ **Industry Standard**: Official Xero integration method
- ✅ **Automatic Refresh**: Tokens refresh automatically when expired
- ✅ **Better Security**: Tokens can be revoked, no static credentials
- ✅ **Better UX**: Clear permission scopes, user authorizes once
- ✅ **Compliance**: Follows Xero's recommended practices

**Impact**: 
- OAuth 2.0 flow implementation (redirect to Xero, callback)
- Token refresh logic in backend
- No manual token entry UI needed

---

#### Decision 4: One Gmail = One Profile
**What**: Each Gmail account can have only one app profile  
**Why**: 
- ✅ **Simpler Data Model**: No complex user-profile relationships
- ✅ **Clear Ownership**: One user, one account, clear audit trail
- ✅ **Reduces Confusion**: No "which profile am I using?" questions
- ✅ **v1 Scope**: Can add multi-profile in future if needed

**Impact**: Database schema: user table with Gmail as unique key

---

#### Decision 5: 30-Minute Session Timeout
**What**: Users logged out after 30 minutes of inactivity  
**Why**: 
- ✅ **Security Balance**: Not too short (annoying) or too long (risky)
- ✅ **Industry Standard**: Common timeout for financial apps
- ✅ **Protects Unattended Sessions**: Prevents unauthorized access

**Impact**: Session management with activity tracking

---

#### Decision 6: 7-Day Remember Me
**What**: Users stay logged in for 7 days via refresh token  
**Why**: 
- ✅ **Convenience**: Regular users don't re-login daily
- ✅ **Security Conscious**: Not indefinite, still requires periodic re-auth
- ✅ **OAuth Best Practice**: Refresh token TTL aligned with security standards

**Impact**: Refresh token storage with 7-day expiration

---

#### Decision 7: GDPR Compliance
**What**: Right to erasure, data export, consent management  
**Why**: 
- ✅ **Legal Requirement**: Mandatory for EU users
- ✅ **Best Practice**: Good for all users regardless of location
- ✅ **Builds Trust**: Transparent data handling

**Impact**: User data deletion endpoints, data export functionality

---

## Feature 002: Chatbot Interface

### 💬 User Experience Architecture

#### Decision 8: Streaming Responses (token-by-token)
**What**: AI responses appear word-by-word like ChatGPT  
**Why**: 
- ✅ **Better Perceived Performance**: Immediate feedback, feels faster
- ✅ **Modern UX**: Users expect this from AI assistants
- ✅ **Engagement**: Users see progress, not just waiting
- ✅ **Early Cancellation**: Users can stop if response is wrong

**Impact**: 
- Server-Sent Events (SSE) implementation
- Frontend streaming display logic
- More complex state management

---

#### Decision 9: Database Persistence (cross-session)
**What**: Conversation history saved to database  
**Why**: 
- ✅ **Cross-Device Access**: Same history on phone/tablet/desktop
- ✅ **No Data Loss**: Survives browser close, crashes
- ✅ **Better UX**: Continuous experience, reference old conversations
- ✅ **Analytics**: Can analyze conversation patterns (anonymized)

**Impact**: 
- Database schema: conversations, messages tables
- User association, timestamp tracking
- More storage requirements

---

#### Decision 10: Status Popup with Reconnect
**What**: Clicking Xero status shows details modal with reconnect button  
**Why**: 
- ✅ **Informative**: Users see why disconnected (token expired, error, etc.)
- ✅ **Actionable**: Clear "Reconnect" button if needed
- ✅ **Non-Intrusive**: Doesn't interrupt chat flow
- ✅ **Context**: Shows org name, connection time, permissions

**Impact**: Status detail modal component, reconnect flow integration

---

#### Decision 11: Floating Calculator Popup
**What**: Calculator appears as floating widget with "Insert to Chat" button  
**Why**: 
- ✅ **Non-Intrusive**: Doesn't take permanent screen space
- ✅ **Contextual**: Available when needed, hidden otherwise
- ✅ **Clear Integration**: "Insert" button shows how to use result
- ✅ **Responsive**: Works on mobile (full-screen modal)

**Impact**: Calculator popup component, result insertion logic

---

#### Decision 12: Basic Calculator Only
**What**: +, -, ×, ÷, %, decimal, negatives (no scientific)  
**Why**: 
- ✅ **Sufficient**: Covers 99% of accounting calculations
- ✅ **Simple UX**: Clean interface, not overwhelming
- ✅ **Avoid Feature Bloat**: Scientific features rarely used
- ✅ **v1 Scope**: Can add advanced features if requested

**Impact**: Simple calculator UI, basic arithmetic engine

---

#### Decision 13: Allow Export (text/JSON)
**What**: Users can export conversation as text or JSON file  
**Why**: 
- ✅ **Data Portability**: Users own their data
- ✅ **External Analysis**: Can process in Excel, scripts
- ✅ **Record Keeping**: Audit trail, documentation
- ✅ **GDPR**: Supports right to data portability

**Impact**: Export button, file generation logic

---

#### Decision 14: Text Search in Conversation
**What**: Search box to find messages within current conversation  
**Why**: 
- ✅ **Essential for Long Chats**: Find specific invoices, amounts, dates
- ✅ **Time Saver**: No scrolling through hundreds of messages
- ✅ **Better UX**: Standard feature in chat apps

**Impact**: Search UI component, text indexing/filtering logic

---

#### Decision 15: Shift+Enter = New Line, Enter = Send
**What**: Standard chat interface keyboard behavior  
**Why**: 
- ✅ **User Expectation**: Same as Slack, Discord, WhatsApp Web
- ✅ **Intuitive**: No learning curve
- ✅ **Multi-line Support**: Easy to write longer messages

**Impact**: Keyboard event handling in input component

---

#### Decision 16: Draft Persistence (local storage)
**What**: Unsent message saved if user navigates away  
**Why**: 
- ✅ **Prevents Data Loss**: Accidental tab close, refresh
- ✅ **Better UX**: Resume where left off
- ✅ **Low Cost**: Browser local storage, no server storage

**Impact**: Local storage save/restore logic

---

#### Decision 17: Infinite Scroll with Lazy Loading
**What**: Load more messages as user scrolls up  
**Why**: 
- ✅ **Performance**: Don't load 1000+ messages at once
- ✅ **Smooth UX**: No pagination clicks, natural scrolling
- ✅ **Scalable**: Handles very long conversations

**Impact**: Scroll event handler, paginated API endpoint

---

#### Decision 18: Relative Timestamps (<24h)
**What**: "2 minutes ago", "5 hours ago" for recent, "Jan 10, 2:30 PM" for older  
**Why**: 
- ✅ **Contextual**: Recent messages more meaningful as relative
- ✅ **Clarity**: Older messages better with absolute time
- ✅ **Best of Both**: Combines benefits of each format

**Impact**: Timestamp formatting logic with 24-hour threshold

---

#### Decision 19: SSE for Streaming, WebSocket for Status
**What**: Two real-time channels for different purposes  
**Why**: 
- ✅ **SSE Perfect for Streaming**: One-way, simple, automatic reconnect
- ✅ **WebSocket for Status**: Bidirectional, push notifications
- ✅ **Right Tool for Job**: Optimized protocols for each use case

**Impact**: SSE endpoint for LLM, WebSocket endpoint for status updates

---

#### Decision 20: 4000 Character Limit
**What**: Max message length of 4000 characters  
**Why**: 
- ✅ **Prevents Abuse**: No massive messages
- ✅ **LLM Context**: Aligned with typical context window limits
- ✅ **Reasonable**: ~600 words, enough for complex queries
- ✅ **Performance**: Prevents UI lag with huge inputs

**Impact**: Character counter, input validation

---

#### Decision 21: No File Attachments (v1)
**What**: Text-only messages in first version  
**Why**: 
- ✅ **Focus**: Core text interaction first
- ✅ **Complexity**: File upload adds storage, security, virus scanning
- ✅ **v1 Scope**: Can add in v2 if needed
- ✅ **Sufficient**: Text queries cover most accounting operations

**Impact**: Simplified implementation, no file handling

---

## Feature 003: Xero Integration via MCP Server

### 🔗 Integration Architecture

#### Decision 22: Cross-Session Persistence (OAuth refresh)
**What**: Connection survives browser close using refresh tokens  
**Why**: 
- ✅ **Seamless UX**: Don't reconnect every time
- ✅ **OAuth Standard**: Refresh token pattern is standard
- ✅ **Reduced Friction**: Less user interaction needed

**Impact**: Refresh token storage, automatic refresh logic

---

#### Decision 23: Confirm CREATE/UPDATE/DELETE, Auto READ
**What**: Ask "Create invoice X?" before creating, but show data immediately when reading  
**Why**: 
- ✅ **Safety First**: Prevent accidental data modifications
- ✅ **Smooth Reads**: Don't interrupt queries with confirmations
- ✅ **Clear Audit**: User explicitly approves changes
- ✅ **Error Recovery**: Easy to catch misinterpretations before execution

**Impact**: Confirmation modal for write operations, categorize operations

---

#### Decision 24: Multi-Organization Support
**What**: Users with multiple Xero orgs can select which to use  
**Why**: 
- ✅ **Common Scenario**: Many users manage multiple businesses
- ✅ **Competitive Feature**: Professional accounting apps support this
- ✅ **Clear Context**: Always know which org you're working with

**Impact**: 
- Org selection UI (dropdown)
- Org context in all requests
- Switch org without disconnecting

---

#### Decision 25: Batch Operations with Confirmation
**What**: "Mark all 5 overdue invoices as sent?" - show summary, confirm  
**Why**: 
- ✅ **Efficiency**: Useful for repetitive tasks
- ✅ **Safety**: Preview before executing multiple changes
- ✅ **Transparency**: User sees exactly what will happen

**Impact**: Batch operation detection, summary UI, batch execution logic

---

#### Decision 26: CREATE/UPDATE for Contacts & Invoices Only
**What**: Can create/update contacts and invoices, read-only for others  
**Why**: 
- ✅ **Core Workflows**: Most common accounting tasks
- ✅ **Conservative Approach**: Start with essential write operations
- ✅ **Reduced Risk**: Fewer ways to accidentally corrupt data
- ✅ **Expandable**: Add more entities based on user feedback

**Impact**: Operation validation, restricted to contact/invoice entities

---

#### Decision 27: Backend-Only Audit Log
**What**: All operations logged, but not user-visible UI  
**Why**: 
- ✅ **Compliance**: Required for accounting data changes
- ✅ **Troubleshooting**: Admins can debug issues
- ✅ **No UI Clutter**: Users don't need to see technical logs
- ✅ **Security**: Track unauthorized access attempts

**Impact**: Database audit table, logging on all operations

---

#### Decision 28: Locale-Based Date Formats
**What**: MM/DD/YYYY for US, DD/MM/YYYY for UK, etc.  
**Why**: 
- ✅ **User Familiarity**: Users see dates in their format
- ✅ **International**: Works globally
- ✅ **Reduces Confusion**: No "is this March 5 or May 3?"

**Impact**: Locale detection, date formatting library

---

#### Decision 29: Summary-First Pagination
**What**: Show top 10 invoices, then "Show all 50 invoices" button  
**Why**: 
- ✅ **Quick Overview**: Most users need recent/important items
- ✅ **Performance**: Don't load everything unless needed
- ✅ **Flexible**: Full data available on demand

**Impact**: Summary limit logic, "Show more" button, full list loading

---

#### Decision 30: Ask Clarifying Questions
**What**: "Which invoice?" when ambiguous  
**Why**: 
- ✅ **Accuracy**: Better to ask than guess wrong
- ✅ **User Control**: User confirms intent
- ✅ **Prevents Errors**: Reduces wrong operations

**Impact**: LLM prompt engineering, clarification detection logic

---

#### Decision 31: Organization Switching Dropdown
**What**: Switch Xero orgs via dropdown in header (no disconnect needed)  
**Why**: 
- ✅ **Convenience**: Fast switching between businesses
- ✅ **Common Use Case**: Users often switch contexts
- ✅ **No Disruption**: Conversation continues in new org context

**Impact**: Org dropdown component, org context switching logic

---

#### Decision 32: Natural Language Help
**What**: Ask "What can you do?" to learn capabilities  
**Why**: 
- ✅ **Conversational**: Aligns with chat interface
- ✅ **Discoverable**: Users can explore features naturally
- ✅ **Example-Based**: Show examples of what's possible

**Impact**: Help examples in system prompt, help command detection

---

#### Decision 33: Auto-Retry on Rate Limits
**What**: If Xero API rate limit hit, wait and retry automatically  
**Why**: 
- ✅ **Transparent**: User doesn't see technical error
- ✅ **Xero Compliance**: Respects API limits
- ✅ **Better UX**: Automatic recovery

**Impact**: Rate limit detection, retry queue, user notification

---

## Feature 004: Secure JSON-RPC MCP Communication

### 🔌 Protocol Layer Architecture

#### Decision 34: OAuth Bearer Token Authentication
**What**: Pass OAuth token in HTTP Authorization header  
**Why**: 
- ✅ **Standard**: HTTP Authorization header is standard
- ✅ **Secure**: Token not in URL or body
- ✅ **Integrated**: Uses same tokens from Feature 001
- ✅ **MCP Compatible**: Likely MCP Server approach

**Impact**: HTTP header construction, token management

---

#### Decision 35: 30s/60s/5s Timeouts
**What**: 30s for standard queries, 60s for reports, 5s for health checks  
**Why**: 
- ✅ **Balanced**: Fast enough for UX, long enough for Xero API delays
- ✅ **Differentiated**: Complex operations get more time
- ✅ **Health Checks**: Fast detection of issues

**Impact**: Timeout configuration per operation type

---

#### Decision 36: HTTPS with TLS 1.2+
**What**: All communication encrypted with modern TLS  
**Why**: 
- ✅ **Security**: Encryption in transit
- ✅ **Industry Standard**: TLS 1.2 minimum everywhere
- ✅ **Certificate Validation**: Prevent MITM attacks

**Impact**: HTTP client configuration, certificate validation

---

#### Decision 37: 50 Concurrent Requests
**What**: Backend supports 50 simultaneous JSON-RPC requests  
**Why**: 
- ✅ **Sufficient**: Handles multiple users with concurrent operations
- ✅ **Resource-Conscious**: Not unlimited, prevents overload
- ✅ **Horizontally Scalable**: More instances if needed

**Impact**: Connection pool sizing, async request handling

---

#### Decision 38: 3 Retries with Exponential Backoff
**What**: Retry failed requests 3 times (1s, 2s, 4s waits)  
**Why**: 
- ✅ **Handles Transient Failures**: Network blips, temporary server issues
- ✅ **Exponential Backoff**: Gives system time to recover
- ✅ **Limited Retries**: Don't retry forever, fail fast if persistent

**Impact**: Retry logic, backoff calculation, max attempt tracking

---

#### Decision 39: Connection Pooling (5-10 connections)
**What**: Reuse HTTP connections instead of creating new ones  
**Why**: 
- ✅ **Performance**: Connection reuse is faster
- ✅ **Resource Efficient**: Fewer connections = less overhead
- ✅ **Standard Practice**: HTTP best practice

**Impact**: HTTP client pool configuration

---

#### Decision 40: No Batch Requests (v1)
**What**: Execute JSON-RPC requests sequentially  
**Why**: 
- ✅ **Simpler**: No batch request/response matching complexity
- ✅ **Sufficient**: Performance acceptable for v1
- ✅ **Clear Errors**: Easier to debug single requests

**Impact**: Sequential request execution

---

#### Decision 41: In-Memory Queue Only
**What**: Queued requests during outages stored in memory  
**Why**: 
- ✅ **Simple**: No database persistence overhead
- ✅ **Acceptable Risk**: Outages rare, queue small
- ✅ **Fast**: In-memory is faster than disk

**Impact**: Queue implementation, data loss on crash (acceptable for v1)

---

#### Decision 42: Strict Validation
**What**: Validate critical fields strictly, lenient on optional  
**Why**: 
- ✅ **Early Error Detection**: Catch problems before MCP Server
- ✅ **Schema Evolution**: Allow MCP Server to add optional fields
- ✅ **Balance**: Safety + flexibility

**Impact**: Validation logic with required/optional distinction

---

#### Decision 43: 10MB Payload Limit
**What**: Maximum JSON request/response size of 10MB  
**Why**: 
- ✅ **Handles Large Reports**: Balance sheets, large invoice lists
- ✅ **Prevents Abuse**: Not unlimited
- ✅ **Memory Safe**: Won't crash with giant payloads

**Impact**: Payload size check, rejection of oversized requests

---

## Pending Items (Non-Blocking)

### MCP Server Documentation Needed

**What's Missing**:
1. Exact transport layer (likely HTTPS, but need confirmation)
2. Complete method list with parameters
3. Tool inventory with JSON schemas

**Why Not Blocking**:
- We've made reasonable assumptions based on MCP standard
- Can adjust during implementation when docs arrive
- Core architecture decisions are finalized

**Plan**:
- Proceed with planning based on assumptions
- Update implementation when docs available
- Minimal changes expected (standard MCP)

---

## Summary

**Total Decisions Made**: 43  
**Critical Decisions**: 15 (100% resolved)  
**Important Decisions**: 28 (93% resolved, 2 pending docs)  

**Architecture Clarity**: ✅ High  
**Ready for Implementation**: ✅ Yes  
**Risk Level**: 🟢 Low (standard patterns, proven technologies)

---

**Next Step**: Run `/plan` for each feature to design technical architecture!
