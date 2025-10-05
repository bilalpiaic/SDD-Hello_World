---
id: PHR-0004
title: Xero Integration via MCP Server Specification
stage: specification
date: 2025-01-10T00:00:00Z
surface: cli
model: claude-3.7-sonnet
feature: xero-integration
branch: 003-xero-integration
user: BILAL
command: /specify
labels: [specification, xero, mcp-server, integration, oauth, crud]
links:
  spec: specs/xero-integration/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - path: specs/xero-integration/spec.md
    status: created
    type: specification
  - path: specs/xero-integration/prompts/
    status: created
    type: directory
tests:
  - category: none
    status: n/a
---

## Prompt

/specify - Xero Integration - Chatbot LLM would be capable to interact with Xero_MCP_Server to use all its available tools upon the user input via OAuth verification - create connection once connected then user may use until it disconnect it or close the app

## Response snapshot

Created comprehensive feature specification for Xero Integration via MCP Server with LLM-powered natural language operations.

### Feature Overview

**Primary Goal**: Enable chatbot LLM to interact with Xero accounting system through Xero MCP Server, allowing users to perform CRUD operations using natural language. Connection established via OAuth remains active until user disconnects or closes application.

### Core Capabilities Specified

1. **Xero Connection via OAuth 2.0**
   - OAuth authorization flow with Xero
   - Secure token storage and management
   - Persistent connection throughout session
   - Manual disconnect capability
   - Automatic reconnection support

2. **MCP Server Integration**
   - Connection to Xero MCP Server
   - Tool discovery and inventory
   - Tool definition retrieval (schemas)
   - Tool validation and execution
   - Error handling and recovery

3. **LLM-Powered Intent Recognition**
   - Natural language request interpretation
   - Tool selection based on intent
   - Parameter extraction from user requests
   - Clarifying questions for ambiguous requests
   - Context maintenance across conversation

4. **CRUD Operations Support**
   - READ: View invoices, contacts, accounts, balances, reports
   - CREATE: Add contacts, invoices, expenses
   - UPDATE: Modify invoices, contacts, statuses
   - DELETE: Remove entities (with confirmation)

5. **Connection Lifecycle Management**
   - Initial connection establishment
   - Connection status monitoring
   - Token refresh handling
   - Expiration detection and notification
   - Graceful disconnection

### Requirements Generated

**64 Functional Requirements** covering:

- **Xero Connection Management** (FR-001 to FR-013)
  - OAuth 2.0 flow initiation
  - Token exchange and secure storage
  - Connection establishment with MCP Server
  - Status indicator updates
  - Manual disconnect capability
  - Token expiration detection
  - Automatic token refresh
  - Reconnection support

- **MCP Server Integration** (FR-014 to FR-022)
  - MCP Server connection with authentication
  - Tool discovery and retrieval
  - Tool existence validation
  - LLM tool definition provisioning
  - Any available tool calling support
  - Parameter validation
  - Response handling and formatting
  - Error translation to user-friendly messages
  - Audit logging

- **LLM Intent Recognition & Tool Calling** (FR-023 to FR-031)
  - Natural language intent interpretation
  - Appropriate tool identification
  - Parameter extraction from requests
  - Clarifying questions for ambiguous requests
  - Required parameter validation
  - User-friendly response formatting
  - Conversation context maintenance
  - Multi-step operation handling
  - Connection requirement recognition

- **CRUD Operations Support** (FR-032 to FR-037)
  - READ operations (invoices, contacts, accounts, etc.)
  - CREATE operations (contacts, invoices, expenses, etc.)
  - UPDATE operations (invoice status, contact details, etc.)
  - DELETE operations (with support questions)
  - Destructive operation confirmation
  - Complex operation summaries

- **Permission & Authorization** (FR-038 to FR-042)
  - Appropriate OAuth scope requests
  - Missing permission detection
  - Re-authorization prompts
  - Permission respect enforcement
  - Organization access validation

- **Data Display & Formatting** (FR-043 to FR-048)
  - Readable formatted display (tables, lists)
  - Relevant detail inclusion
  - Currency formatting with symbols
  - User-friendly date formatting
  - Large dataset handling (summarize/paginate)
  - Detailed data drill-down

- **Error Handling & Recovery** (FR-049 to FR-055)
  - Xero API error handling
  - MCP Server failure handling
  - Network interruption handling
  - Clear non-technical error messages
  - Operation retry capability
  - Rate limiting notifications
  - Service unavailability detection

- **Operation Feedback** (FR-056 to FR-060)
  - Loading indicators during operations
  - Success confirmation messages
  - Data change details in confirmations
  - Operation timestamp audit trail
  - Warning/issue notifications

- **Multi-Organization Support** (FR-061 to FR-064)
  - Multiple organization detection
  - Organization selection mechanism
  - Current organization display
  - Organization switching capability

**24 Non-Functional Requirements** covering:
- Performance (connection <5s, simple reads <2s, complex ops <10s)
- Reliability (rate limit handling, operation queuing, graceful recovery)
- Security (encrypted tokens, no plain text logging, injection prevention, audit logging)
- Usability (connection <2 min, 90%+ intent accuracy, clear errors, operation discovery)
- Scalability (large datasets, concurrent users)
- Compliance (Xero API terms, OAuth best practices, data protection)

### Key Entities Identified

1. **Xero Connection** - Active connection state with tokens, status, organization, permissions
2. **MCP Tool Definition** - Available operations with schemas, descriptions, permissions
3. **Operation Request** - User-initiated operation with intent, tool, parameters, results
4. **Operation Audit Log** - Historical record of all operations for compliance
5. **Xero Organization** - User's Xero orgs (if multi-org supported)

### Integration Flow Examples

**Example 1: Simple Read Operation**
```
User: "Show me my unpaid invoices"
LLM: Identifies intent → Selects get_invoices tool → Extracts status filter
System: Validates connection → Calls MCP → Retrieves data → Formats response
Output: "You have 3 unpaid invoices totaling $5,432.00..." + formatted list
```

**Example 2: Create Operation**
```
User: "Create a new contact for ABC Company, email info@abc.com"
LLM: Identifies create_contact → Extracts parameters
System: [Optional confirm] → Validates connection → Calls MCP → Creates contact
Output: "Successfully created contact 'ABC Company' (ID: 12345)"
```

**Example 3: Ambiguous Request**
```
User: "Show me the invoice"
LLM: Recognizes missing info → Asks clarification
System: "Which invoice? Specify by number, contact name, or date"
User: "The one from last week for XYZ Corp"
LLM: Extracts filters → Selects tool → Retrieves → Displays
```

### Critical Clarifications Needed (20 Total)

**Blocking Clarifications:**

1. **Xero MCP Server Tool Inventory**: What specific tools are available?
   - **Critical**: Need actual tool list and schemas from Xero MCP Server documentation
   - Expected categories: get/create/update/delete for invoices, contacts, accounts, etc.

2. **Connection Persistence Scope**: Persist across browser sessions or session-only?
   - **Recommendation**: Persist using refresh tokens (better UX, seamless experience)

3. **Operation Confirmation Level**: Confirm destructive ops or trust LLM?
   - **Recommendation**: Confirm CREATE/UPDATE/DELETE, auto-execute READ

4. **Multi-Organization Support**: Support multiple Xero orgs?
   - **Recommendation**: Yes, with selection prompt on connection

**Important Clarifications:**

5. Automatic token refresh or manual?
6. Batch operations support?
7. Which entities support CREATE/UPDATE/DELETE?
8. Audit log visible in UI or backend-only?
9. Date format preference?
10. Large dataset pagination strategy?
11. LLM clarification question aggressiveness?
12. Account switching without disconnect?
13. Operation discovery mechanism?
14. Rate limit handling strategy?
15. Compliance requirements?

**Nice-to-Have:**

16. Auto-reconnect behavior on app open?
17. Complex operation preview?
18. Xero webhooks for real-time updates?
19. Bulk data import support?
20. Specific Xero module support (inventory, payroll, projects)?

### User Journey Defined

**Initial Connection:**
1. User opens chatbot (authenticated)
2. Sees "Not Connected" status
3. Initiates Xero connection
4. OAuth flow redirects to Xero
5. User grants permissions
6. Redirects back, establishes MCP connection
7. Status updates to "Connected"
8. User can perform operations

**Natural Language Operations:**
1. User types: "Show me my unpaid invoices"
2. LLM interprets intent and selects tool
3. System executes via MCP Server
4. Formats and displays results
5. User asks follow-ups in context

**Connection Lifecycle:**
- Connection persists throughout session
- Survives page refreshes [NEEDS CLARIFICATION]
- Manual disconnect available
- Auto-handles token refresh
- Detects expiration and prompts reconnect

### Acceptance Scenarios

Defined 10 primary acceptance scenarios covering:
1. Automatic connection attempt on app open
2. Connection prompt for Xero operations when disconnected
3. Natural language query successful execution
4. Create operation with confirmation workflow
5. Token expiration detection and reconnection
6. Manual disconnect functionality
7. Ambiguous request clarification
8. Rate limit notification
9. Multi-organization selection
10. Operation failure with clear error messaging

### Edge Cases Identified

- Missing permissions for requested operation
- LLM misinterprets user intent
- Non-existent Xero entity operations
- Multiple operations in single message
- Xero API downtime
- Empty Xero account (no data)
- Insufficient data in user request
- OAuth callback failure
- Connection drops mid-operation
- Multiple Xero account switching
- LLM hallucinating unavailable capabilities
- Batch operation requests

### Dependencies

**Critical Dependencies:**
- Feature 001: OAuth Authentication (user login)
- Feature 002: Chatbot Interface (UI interaction)
- Xero OAuth 2.0 service
- Xero API service
- Xero MCP Server (properly configured)
- Gemini 2.5 Flash with tool calling
- Backend for OAuth flow and MCP communication

**Key Assumptions:**
- User has Xero account with organization(s)
- User can authorize app access
- Xero MCP Server follows Model Context Protocol spec
- LLM can map natural language to structured tool calls
- OAuth tokens can be securely managed

### Expected Xero MCP Server Tools

**Note**: Actual tools depend on implementation. Common expected:

**Read**: get_invoices, get_invoice, get_contacts, get_contact, get_accounts, get_bank_transactions, get_balance_sheet, get_profit_loss, get_organization

**Create**: create_contact, create_invoice, create_expense, create_bank_transaction

**Update**: update_invoice, update_contact

**Delete**: delete_contact (if supported)

[NEEDS CLARIFICATION: Exact tool inventory from Xero MCP Server]

### Design Principles Applied

Aligned with constitution:
- ✅ **AI-First Architecture**: OpenAI Agentic SDK patterns, tool calling, streaming
- ✅ **Security-First**: OAuth 2.0, encrypted tokens, audit logging, injection prevention
- ✅ **Xero MCP Integration**: Model Context Protocol server architecture
- ✅ **Performance Standards**: Defined response time targets
- ✅ **Error Handling**: Graceful degradation, clear user messages
- ✅ **No Implementation Details**: Avoided tech stack specifics

### Out of Scope

- Building/modifying Xero MCP Server itself
- Direct Xero API integration (using MCP abstraction)
- Xero mobile app integration
- Offline Xero operations
- Real-time data sync (polling-based instead)
- Custom report builder UI
- Data export to other systems
- Automated recurring operations
- Payroll operations (unless MCP provides)
- Projects/time tracking (unless MCP provides)
- Advanced financial analytics beyond MCP

## Outcome

- ✅ Impact: Comprehensive Xero Integration specification created with 64 functional requirements, 24 non-functional requirements, 10 acceptance scenarios, and 20 clarifications identified
- 🧪 Tests: No tests required for specification phase (tests will be defined in /tasks phase)
- 📁 Files: Created `specs/xero-integration/spec.md` (30KB), established feature-specific prompts directory
- 🔁 Next prompts:
  - **CRITICAL**: Obtain Xero MCP Server tool documentation/inventory
  - User provides clarifications on 20 marked items (especially: tool inventory, persistence, confirmation level, multi-org)
  - `/plan` after clarifications resolved to design technical architecture
  - Consider `/adr` for OAuth flow design, MCP communication protocol, operation confirmation pattern, tool calling strategy
- 🧠 Reflection: Specification successfully captured the natural language → LLM → MCP Server → Xero API flow. This feature is the **core value proposition** of the application, enabling conversational accounting operations. Key architectural decision needed: operation confirmation level (trust LLM vs. always confirm). The MCP Server abstraction provides clean separation between LLM logic and Xero API complexity. Strong dependency on actual Xero MCP Server tool inventory - need documentation to finalize spec. Integration patterns align well with constitution's OpenAI Agentic SDK approach. Ready for clarification and tool inventory before architectural planning.
