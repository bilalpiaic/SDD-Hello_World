# Feature Specification: Secure JSON-RPC Communication with MCP Server

**Feature Branch**: `004-json-rpc-mcp`  
**Created**: 2025-01-10  
**Status**: Ready for Planning (pending MCP transport confirmation)  
**Input**: User description: "secure json-RPC use in this project to interact with MCP Server"

## Execution Flow (main)
```
1. Parse user description from Input ✓
   → Feature: Secure JSON-RPC protocol implementation for MCP Server communication
2. Extract key concepts from description ✓
   → Actors: Backend service, MCP Server
   → Actions: Send JSON-RPC requests, receive responses, handle notifications
   → Protocol: JSON-RPC 2.0 specification
   → Security: Secure communication, authentication, encryption
   → Integration: Model Context Protocol (MCP) standard
3. For each unclear aspect:
   → [NEEDS CLARIFICATION: JSON-RPC transport layer - HTTP, WebSocket, or stdio?]
   → [NEEDS CLARIFICATION: Authentication mechanism for MCP Server?]
   → [NEEDS CLARIFICATION: Should support batch requests?]
   → [NEEDS CLARIFICATION: How to handle JSON-RPC notifications (one-way messages)?]
   → [NEEDS CLARIFICATION: Timeout values for requests?]
   → [NEEDS CLARIFICATION: Request retry strategy?]
   → [NEEDS CLARIFICATION: Connection pooling needed?]
4. Fill User Scenarios & Testing section ✓
5. Generate Functional Requirements ✓
6. Identify Key Entities ✓
7. Run Review Checklist - WARN: Spec has clarification needs
```

---

## ⚡ Quick Guidelines
- ✅ Focus on WHAT users need and WHY
- ❌ Avoid HOW to implement (no tech stack, APIs, code structure)
- 👥 Written for business stakeholders, not developers

---

## User Scenarios & Testing

### Primary User Story

**As a** backend service developer,  
**I want to** communicate with the Xero MCP Server using secure JSON-RPC 2.0 protocol,  
**So that** the application can reliably invoke MCP tools, handle responses, manage errors, and maintain secure authenticated connections without exposing sensitive data or suffering from protocol-level vulnerabilities.

### System Integration Journey

1. **Initial MCP Server Connection**
   - Backend service starts up
   - System establishes connection to MCP Server [NEEDS CLARIFICATION: connection type?]
   - System performs authentication handshake with MCP Server [NEEDS CLARIFICATION: auth method?]
   - MCP Server validates credentials
   - Connection is established and ready for JSON-RPC requests
   - System receives MCP Server capabilities and available tools

2. **Discovering Available Tools**
   - System sends JSON-RPC request: `tools/list` method
   - MCP Server responds with list of available tools and schemas
   - System validates response format (JSON-RPC 2.0 compliance)
   - System caches tool definitions for quick access
   - Tools are made available to LLM for selection

3. **Invoking MCP Tool (Standard Flow)**
   - LLM selects tool to execute (e.g., `get_invoices`)
   - System constructs JSON-RPC 2.0 request with:
     - Unique request ID
     - Method name (tool name)
     - Parameters (validated against schema)
     - JSON-RPC version ("2.0")
   - System sends request to MCP Server securely
   - System waits for response with timeout [NEEDS CLARIFICATION: timeout duration?]
   - MCP Server processes request and returns JSON-RPC response
   - System validates response structure
   - System extracts result data or error information
   - System returns data to LLM for formatting

4. **Handling Successful Response**
   - MCP Server returns JSON-RPC success response
   - Response includes request ID matching original request
   - Response includes "result" field with tool execution data
   - System validates response schema
   - System logs successful operation
   - System returns result to calling component

5. **Handling Error Response**
   - MCP Server returns JSON-RPC error response
   - Response includes request ID and "error" object
   - Error object contains: code, message, optional data
   - System categorizes error (client error, server error, protocol error)
   - System logs error details
   - System translates error to user-friendly message
   - System decides on retry strategy based on error type

6. **Connection Failure Recovery**
   - Connection to MCP Server is lost
   - System detects connection failure
   - Pending requests are marked as failed or queued for retry
   - System attempts reconnection with exponential backoff
   - System re-authenticates upon reconnection
   - Queued requests are retried if still valid
   - Users are notified of service disruption and recovery

7. **Request Timeout Handling**
   - JSON-RPC request exceeds timeout threshold
   - System cancels waiting for response
   - System logs timeout event with request details
   - System determines if retry is appropriate
   - System notifies user of operation delay/failure
   - System maintains system stability (no hanging connections)

8. **Security and Authentication**
   - All communication encrypted in transit [NEEDS CLARIFICATION: TLS required?]
   - Authentication credentials never logged in plain text
   - OAuth tokens included in requests securely [NEEDS CLARIFICATION: token transmission method?]
   - Request/response payloads validated for injection attacks
   - Rate limiting applied to prevent abuse
   - Audit trail maintained for all requests

### Acceptance Scenarios

1. **Given** the backend service starts, **When** it attempts to connect to MCP Server, **Then** the connection is established securely, authentication succeeds, and tool list is retrieved via JSON-RPC.

2. **Given** an established MCP connection, **When** the system sends a valid JSON-RPC 2.0 request (e.g., `tools/list`), **Then** the MCP Server responds with valid JSON-RPC 2.0 response containing tool definitions.

3. **Given** a tool invocation request, **When** the system constructs and sends JSON-RPC request with valid parameters, **Then** the MCP Server executes the tool and returns result in JSON-RPC response format with matching request ID.

4. **Given** a tool invocation with invalid parameters, **When** the system sends the request, **Then** the MCP Server returns JSON-RPC error response with appropriate error code and descriptive message.

5. **Given** an active MCP connection, **When** the connection is unexpectedly lost, **Then** the system detects the failure, queues pending requests, attempts reconnection, and retries queued requests upon successful reconnection.

6. **Given** a JSON-RPC request is sent, **When** the request exceeds timeout threshold without response, **Then** the system cancels the request, logs the timeout, and handles gracefully without blocking other operations.

7. **Given** multiple concurrent tool invocations, **When** the system sends multiple JSON-RPC requests, **Then** each request has unique ID, responses are correctly matched to requests, and operations complete independently.

8. **Given** MCP Server returns malformed JSON-RPC response, **When** the system receives it, **Then** the system detects invalid format, logs the error, and handles gracefully without crashing.

9. **Given** authentication credentials expire, **When** subsequent requests fail with authentication error, **Then** the system detects credential expiration, re-authenticates, and retries the request.

10. **Given** system shutdown is initiated, **When** there are pending JSON-RPC requests, **Then** the system waits for in-flight requests to complete (with timeout), gracefully closes MCP connection, and logs shutdown events.

### Edge Cases

- **What happens when** MCP Server sends response with wrong request ID?
  - System should detect mismatch, log warning, and not process response incorrectly
  
- **What happens when** JSON-RPC request payload is too large?
  - System should detect size limit, reject request, and log error [NEEDS CLARIFICATION: size limits?]
  
- **What happens when** MCP Server is slow to respond but within timeout?
  - System should continue waiting, show progress indicator to user if applicable
  
- **What happens when** simultaneous requests are made to same tool?
  - System should handle concurrently with unique IDs, no request confusion
  
- **What happens when** MCP Server supports JSON-RPC notifications (one-way)?
  - System should handle notifications appropriately [NEEDS CLARIFICATION: notification support needed?]
  
- **What happens when** network has intermittent connectivity?
  - System should implement retry with exponential backoff, not flood network
  
- **What happens when** MCP Server version changes incompatibly?
  - System should detect version mismatch during handshake and alert
  
- **What happens when** request contains special characters or encoding issues?
  - System should properly encode/decode JSON, handle UTF-8 correctly
  
- **What happens when** circular reference exists in request/response data?
  - System should detect and prevent circular references during serialization
  
- **What happens when** MCP Server returns partial success (batch requests)?
  - System should handle mixed results appropriately [NEEDS CLARIFICATION: batch support?]
  
- **What happens when** system resources are exhausted (memory, connections)?
  - System should implement resource limits, reject new requests gracefully
  
- **What happens when** request requires streaming response (large dataset)?
  - System should support chunked/streaming responses [NEEDS CLARIFICATION: streaming support?]

## Requirements

### Functional Requirements

**JSON-RPC Protocol Implementation**

- **FR-001**: System MUST implement JSON-RPC 2.0 specification for all MCP Server communication

- **FR-002**: System MUST construct JSON-RPC requests with required fields: `jsonrpc` ("2.0"), `method`, `params`, `id`

- **FR-003**: System MUST generate unique request IDs for each JSON-RPC request (UUID or sequential)

- **FR-004**: System MUST support JSON-RPC requests with both positional (array) and named (object) parameters

- **FR-005**: System MUST validate JSON-RPC response format before processing (contains `jsonrpc`, `id`, and either `result` or `error`)

- **FR-006**: System MUST match JSON-RPC responses to original requests using request ID

- **FR-007**: System MUST handle JSON-RPC error responses with standard error codes (-32700 to -32603, and application-specific codes)

- **FR-008**: System MUST support JSON-RPC notifications (requests without `id` field) [NEEDS CLARIFICATION: if needed]

- **FR-009**: System MUST support JSON-RPC batch requests (array of request objects) [NEEDS CLARIFICATION: if needed]

- **FR-010**: System MUST reject JSON-RPC responses with invalid structure or missing required fields

**MCP Server Connection Management**

- **FR-011**: System MUST establish connection to MCP Server on backend service startup

- **FR-012**: System MUST support connection via [NEEDS CLARIFICATION: HTTP/HTTPS, WebSocket, stdio, or other transport]

- **FR-013**: System MUST perform authentication handshake with MCP Server before sending tool requests [NEEDS CLARIFICATION: auth mechanism]

- **FR-014**: System MUST maintain persistent connection to MCP Server throughout application lifetime

- **FR-015**: System MUST detect MCP Server connection failures and attempt reconnection

- **FR-016**: System MUST implement exponential backoff for reconnection attempts (e.g., 1s, 2s, 4s, 8s, max 60s)

- **FR-017**: System MUST limit maximum reconnection attempts before alerting operations team [NEEDS CLARIFICATION: max attempts?]

- **FR-018**: System MUST gracefully close MCP Server connection on application shutdown

- **FR-019**: System MUST wait for in-flight requests to complete before shutdown (with timeout)

**Tool Discovery and Management**

- **FR-020**: System MUST send `tools/list` JSON-RPC request to discover available MCP tools on connection

- **FR-021**: System MUST parse and cache tool definitions (name, description, parameters schema) from response

- **FR-022**: System MUST validate tool definitions contain required fields (name, schema)

- **FR-023**: System MUST refresh tool list if MCP Server indicates tools have changed [NEEDS CLARIFICATION: change notification mechanism]

- **FR-024**: System MUST provide tool definitions to LLM for intelligent tool selection

**Tool Invocation**

- **FR-025**: System MUST construct JSON-RPC request for tool invocation with method name matching tool name

- **FR-026**: System MUST validate tool parameters against schema before sending request

- **FR-027**: System MUST include authentication tokens in tool invocation requests [NEEDS CLARIFICATION: token location - params, headers, or auth layer?]

- **FR-028**: System MUST send JSON-RPC request to MCP Server and await response

- **FR-029**: System MUST implement request timeout mechanism (default: [NEEDS CLARIFICATION: timeout value?])

- **FR-030**: System MUST handle timeout by canceling request and returning error to caller

- **FR-031**: System MUST support concurrent tool invocations with proper request/response matching

- **FR-032**: System MUST extract result data from successful JSON-RPC response

- **FR-033**: System MUST extract error information from failed JSON-RPC response (code, message, data)

**Error Handling and Recovery**

- **FR-034**: System MUST categorize JSON-RPC errors by error code:
  - Parse error (-32700)
  - Invalid request (-32600)
  - Method not found (-32601)
  - Invalid params (-32602)
  - Internal error (-32603)
  - Application-specific errors

- **FR-035**: System MUST translate JSON-RPC error codes to user-friendly messages

- **FR-036**: System MUST log all JSON-RPC errors with full context (request, response, error details)

- **FR-037**: System MUST implement retry logic for transient errors (network, timeout, server errors)

- **FR-038**: System MUST NOT retry for client errors (invalid params, method not found)

- **FR-039**: System MUST implement exponential backoff for retries (e.g., 1s, 2s, 4s)

- **FR-040**: System MUST limit maximum retry attempts per request (default: [NEEDS CLARIFICATION: max retries?])

- **FR-041**: System MUST handle malformed JSON responses without crashing

- **FR-042**: System MUST detect and handle response ID mismatch errors

**Security Requirements**

- **FR-043**: System MUST encrypt all JSON-RPC communication in transit using TLS/SSL [NEEDS CLARIFICATION: TLS version?]

- **FR-044**: System MUST validate MCP Server SSL certificate (no self-signed in production) [NEEDS CLARIFICATION: cert validation rules?]

- **FR-045**: System MUST authenticate with MCP Server using secure credentials [NEEDS CLARIFICATION: API key, OAuth, mutual TLS?]

- **FR-046**: System MUST never log authentication credentials or OAuth tokens in plain text

- **FR-047**: System MUST sanitize request parameters to prevent injection attacks

- **FR-048**: System MUST validate response data to prevent malicious payload execution

- **FR-049**: System MUST implement rate limiting for JSON-RPC requests to prevent abuse [NEEDS CLARIFICATION: rate limits?]

- **FR-050**: System MUST audit log all JSON-RPC requests with timestamp, method, and result status

- **FR-051**: System MUST redact sensitive data from logs (tokens, credentials, PII)

**Request Management**

- **FR-052**: System MUST queue JSON-RPC requests when MCP Server is temporarily unavailable

- **FR-053**: System MUST limit request queue size to prevent memory exhaustion [NEEDS CLARIFICATION: queue size limit?]

- **FR-054**: System MUST prioritize queued requests on reconnection (FIFO or priority-based) [NEEDS CLARIFICATION: prioritization?]

- **FR-055**: System MUST track request lifecycle (pending, sent, completed, failed, timeout)

- **FR-056**: System MUST provide request status visibility for monitoring and debugging

- **FR-057**: System MUST cancel stale queued requests after expiration time [NEEDS CLARIFICATION: expiration time?]

**Response Processing**

- **FR-058**: System MUST parse JSON-RPC response JSON safely (handle malformed JSON)

- **FR-059**: System MUST validate response JSON structure against JSON-RPC 2.0 schema

- **FR-060**: System MUST validate result data against expected tool response schema [NEEDS CLARIFICATION: schema validation strictness?]

- **FR-061**: System MUST handle large response payloads efficiently [NEEDS CLARIFICATION: size limits and streaming?]

- **FR-062**: System MUST decode response data correctly (UTF-8, special characters)

- **FR-063**: System MUST extract and process response metadata (execution time, warnings, etc.)

**Monitoring and Observability**

- **FR-064**: System MUST log all JSON-RPC requests with: timestamp, request ID, method, parameters (sanitized)

- **FR-065**: System MUST log all JSON-RPC responses with: timestamp, request ID, result status, execution time

- **FR-066**: System MUST track JSON-RPC metrics: request count, success rate, failure rate, average response time

- **FR-067**: System MUST emit events for monitoring: connection established, connection lost, request sent, response received, error occurred

- **FR-068**: System MUST provide health check endpoint indicating MCP Server connection status

- **FR-069**: System MUST alert when error rate exceeds threshold [NEEDS CLARIFICATION: error rate threshold?]

- **FR-070**: System MUST alert when connection is down for extended period [NEEDS CLARIFICATION: alert threshold?]

### Non-Functional Requirements

**Performance**

- **NFR-001**: JSON-RPC request serialization MUST complete within 50ms

- **NFR-002**: JSON-RPC response deserialization MUST complete within 50ms

- **NFR-003**: Request/response matching by ID MUST complete within 10ms

- **NFR-004**: System MUST support minimum 100 concurrent JSON-RPC requests [NEEDS CLARIFICATION: concurrency requirement?]

- **NFR-005**: System MUST handle JSON-RPC payloads up to [NEEDS CLARIFICATION: size limit] MB

- **NFR-006**: Connection establishment to MCP Server MUST complete within 5 seconds

**Reliability**

- **NFR-007**: JSON-RPC implementation MUST be 99.9% reliable (correct request/response handling)

- **NFR-008**: System MUST successfully retry and complete 95% of transient failures

- **NFR-009**: System MUST detect connection failures within 5 seconds

- **NFR-010**: System MUST recover from connection failures within 30 seconds (excluding MCP Server downtime)

- **NFR-011**: Request queue MUST persist across application restarts [NEEDS CLARIFICATION: persistence needed?]

**Security**

- **NFR-012**: All JSON-RPC communication MUST use TLS 1.2 or higher

- **NFR-013**: Authentication credentials MUST be rotated regularly (at least quarterly)

- **NFR-014**: System MUST comply with OWASP Top 10 security guidelines

- **NFR-015**: Audit logs MUST be tamper-proof and retained for [NEEDS CLARIFICATION: retention period]

- **NFR-016**: System MUST pass security vulnerability scanning with no high/critical issues

**Maintainability**

- **NFR-017**: JSON-RPC implementation MUST be decoupled from business logic (abstraction layer)

- **NFR-018**: System MUST support easy switching between MCP Server instances (configuration-based)

- **NFR-019**: Error messages MUST be clear, actionable, and include troubleshooting guidance

- **NFR-020**: Code MUST be documented with JSON-RPC protocol specifics and MCP integration details

**Scalability**

- **NFR-021**: System MUST support horizontal scaling (multiple backend instances connecting to MCP)

- **NFR-022**: JSON-RPC client MUST support connection pooling [NEEDS CLARIFICATION: pooling needed?]

- **NFR-023**: System MUST handle increased load without degrading response times beyond 20%

**Compatibility**

- **NFR-024**: System MUST be compatible with JSON-RPC 2.0 specification (strict compliance)

- **NFR-025**: System MUST be compatible with Model Context Protocol (MCP) specification

- **NFR-026**: System MUST support MCP Server version negotiation [NEEDS CLARIFICATION: version support?]

- **NFR-027**: System MUST handle backward-compatible MCP Server updates gracefully

### Key Entities

- **JSON-RPC Request**: Represents outbound request to MCP Server
  - Request ID (unique identifier)
  - JSON-RPC version ("2.0")
  - Method name (tool name)
  - Parameters (validated data)
  - Timestamp (when created)
  - Status (pending, sent, completed, failed, timeout)
  - Retry count
  - Associated user/session context

- **JSON-RPC Response**: Represents inbound response from MCP Server
  - Request ID (matching request)
  - JSON-RPC version ("2.0")
  - Result data (if successful)
  - Error object (if failed)
    - Error code
    - Error message
    - Error data (optional)
  - Timestamp (when received)
  - Execution time

- **MCP Connection**: Represents connection to MCP Server
  - Connection ID
  - Connection status (connecting, connected, disconnected, error)
  - MCP Server endpoint/address
  - Authentication state
  - Connection established timestamp
  - Last activity timestamp
  - Reconnection attempt count
  - Available tools cache

- **Tool Definition**: Represents MCP tool metadata
  - Tool name
  - Tool description
  - Parameters schema (JSON Schema)
  - Return value schema
  - Required permissions
  - Category (read, create, update, delete)

- **Request Queue**: Represents pending requests during outage
  - Queue entries (list of requests)
  - Queue size limit
  - Priority order
  - Expiration timestamps

- **Audit Log Entry**: Represents logged JSON-RPC interaction
  - Timestamp
  - Request ID
  - Method name
  - Parameters (sanitized)
  - Result status (success, error, timeout)
  - Error details (if applicable)
  - Execution time
  - User/session context

---

## Dependencies & Assumptions

### Dependencies
- Model Context Protocol (MCP) specification compliance
- JSON-RPC 2.0 specification compliance
- MCP Server availability and proper configuration
- Network connectivity between backend and MCP Server
- TLS/SSL certificates for encrypted communication
- Authentication mechanism supported by MCP Server

### Assumptions
- MCP Server implements JSON-RPC 2.0 correctly
- MCP Server is hosted on reliable infrastructure
- Network latency between backend and MCP Server is reasonable (<100ms)
- MCP Server supports concurrent connections from multiple clients
- JSON-RPC request/response sizes are within reasonable limits
- MCP Server provides tool definitions in standard format

### MCP Protocol Specifics

**Standard MCP Methods (Expected via JSON-RPC):**
- `initialize` - Initialize connection and exchange capabilities
- `tools/list` - Get list of available tools
- `tools/call` - Invoke specific tool with parameters
- `resources/list` - List available resources (if supported)
- `prompts/list` - List available prompts (if supported)

[NEEDS CLARIFICATION: Exact MCP methods supported by Xero MCP Server]

### Transport Layer Options

**Possible Transport Mechanisms:**
1. **HTTP/HTTPS POST** - Stateless, JSON-RPC over HTTP
2. **WebSocket** - Persistent bidirectional connection
3. **stdio** - Standard input/output (for subprocess communication)
4. **SSE (Server-Sent Events)** - Server-to-client streaming

[NEEDS CLARIFICATION: Which transport mechanism does Xero MCP Server use?]

### Out of Scope (For This Feature)
- Building or hosting the MCP Server itself
- Modifying JSON-RPC 2.0 or MCP specifications
- Implementing custom JSON-RPC extensions beyond spec
- Supporting JSON-RPC 1.0 or other legacy versions
- Implementing MCP Server discovery mechanisms (fixed endpoint)
- Load balancing between multiple MCP Servers
- Circuit breaker pattern (can be added in future iteration)
- GraphQL or other non-JSON-RPC protocols

---

## JSON-RPC Message Examples

### Example 1: Tool Discovery Request
```json
{
  "jsonrpc": "2.0",
  "method": "tools/list",
  "params": {},
  "id": "req_123e4567-e89b-12d3-a456-426614174000"
}
```

### Example 2: Tool Discovery Response
```json
{
  "jsonrpc": "2.0",
  "result": {
    "tools": [
      {
        "name": "get_invoices",
        "description": "Retrieve invoices from Xero",
        "inputSchema": {
          "type": "object",
          "properties": {
            "status": { "type": "string", "enum": ["DRAFT", "SUBMITTED", "AUTHORISED", "PAID"] },
            "contactId": { "type": "string" }
          }
        }
      }
    ]
  },
  "id": "req_123e4567-e89b-12d3-a456-426614174000"
}
```

### Example 3: Tool Invocation Request
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "get_invoices",
    "arguments": {
      "status": "AUTHORISED"
    }
  },
  "id": "req_987fcdeb-51a2-43f7-8765-ba9876543210"
}
```

### Example 4: Successful Tool Response
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Found 3 authorised invoices: ..."
      }
    ]
  },
  "id": "req_987fcdeb-51a2-43f7-8765-ba9876543210"
}
```

### Example 5: Error Response
```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32602,
    "message": "Invalid params: status must be one of DRAFT, SUBMITTED, AUTHORISED, PAID",
    "data": {
      "field": "status",
      "provided": "INVALID_STATUS"
    }
  },
  "id": "req_987fcdeb-51a2-43f7-8765-ba9876543210"
}
```

### Example 6: Batch Request (if supported)
```json
[
  {
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": { "name": "get_invoices", "arguments": {} },
    "id": "req_001"
  },
  {
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": { "name": "get_contacts", "arguments": {} },
    "id": "req_002"
  }
]
```

---

## Security Considerations

### Authentication Options
1. **API Key in Headers** - Static key passed with each request
2. **OAuth 2.0 Bearer Token** - Dynamic token in Authorization header
3. **Mutual TLS** - Client certificate authentication
4. **JSON-RPC Auth Method** - Authentication via JSON-RPC method call

[NEEDS CLARIFICATION: Which authentication method does MCP Server require?]

### Data Protection
- Encrypt all data in transit (TLS 1.2+)
- Validate and sanitize all input parameters
- Redact sensitive data from logs
- Implement request signing to prevent tampering [NEEDS CLARIFICATION: signing required?]
- Rate limit to prevent DoS attacks
- Audit all operations for compliance

### Error Information Disclosure
- Never expose internal system details in error messages
- Provide generic errors to client, detailed errors to logs
- Sanitize stack traces and system paths
- Validate error responses to prevent information leakage

---

## Review & Acceptance Checklist

### Content Quality
- [x] No implementation details (languages, frameworks, APIs)
- [x] Focused on system integration needs and reliability
- [x] Written for technical architects and stakeholders
- [x] All mandatory sections completed

### Requirement Completeness
- [ ] ⚠️ **BLOCKED**: [NEEDS CLARIFICATION] markers remain - 26 clarifications needed
- [x] Requirements are testable and unambiguous (where specified)
- [x] Success criteria are measurable
- [x] Scope is clearly bounded
- [x] Dependencies and assumptions identified

---

## Clarifications Resolved

### Critical Decisions (ACCEPTED)

1. **Transport Layer**: ⚠️ **PENDING DOCUMENTATION**
   - **Decision**: Assume HTTPS POST (JSON-RPC over HTTP/HTTPS)
   - **Rationale**: Most common MCP Server transport, simple, firewall-friendly
   - **Action**: Confirm with actual MCP Server documentation when available
   - **Impact**: HTTP client implementation, connection management, request/response handling

2. **Authentication Mechanism**: ✅ **RESOLVED**
   - **Decision**: OAuth 2.0 Bearer Token in Authorization header
   - **Rationale**: Standard secure authentication, integrates with Feature 001 OAuth tokens
   - **Impact**: Token management, header construction, token refresh handling

3. **MCP Methods**: ⚠️ **PENDING DOCUMENTATION**
   - **Decision**: Assume standard MCP protocol methods: initialize, tools/list, tools/call
   - **Rationale**: Model Context Protocol standard methods
   - **Action**: Confirm exact methods from MCP Server documentation when available
   - **Impact**: Method implementations, parameter handling

4. **Timeout Values**: ✅ **RESOLVED**
   - **Decision**: 30s standard operations, 60s complex operations, 5s health checks
   - **Rationale**: Balance responsiveness and reliability, allow for Xero API delays
   - **Impact**: Timeout configuration, error handling

### Important Decisions (ACCEPTED)

5. **Batch Request Support**: ✅ **RESOLVED**
   - **Decision**: Not in v1 (execute requests sequentially)
   - **Rationale**: Simpler implementation, sufficient for initial version

6. **Notification Support**: ✅ **RESOLVED**
   - **Decision**: Not required (request-response only)
   - **Rationale**: Standard JSON-RPC workflow sufficient, simplifies implementation

7. **Request Size Limits**: ✅ **RESOLVED**
   - **Decision**: 10MB maximum payload size
   - **Rationale**: Handles large datasets (reports, invoice lists), reasonable limit

8. **Concurrent Requests**: ✅ **RESOLVED**
   - **Decision**: Support 50 concurrent requests per backend instance
   - **Rationale**: Sufficient for expected load, scalable via horizontal scaling

9. **TLS Requirements**: ✅ **RESOLVED**
   - **Decision**: TLS 1.2+ required, strict certificate validation in production
   - **Rationale**: Security best practice, industry standard

10. **Rate Limiting**: ✅ **RESOLVED**
   - **Decision**: Respect Xero API rate limits (60 calls/min), implement client-side rate limiting
   - **Rationale**: Xero API compliance, prevent throttling

11. **Retry Strategy**: ✅ **RESOLVED**
   - **Decision**: Max 3 retries with exponential backoff (1s, 2s, 4s)
   - **Rationale**: Balance recovery and performance, standard retry pattern

12. **Queue Persistence**: ✅ **RESOLVED**
   - **Decision**: No persistence (in-memory queue only)
   - **Rationale**: Simpler implementation, acceptable data loss risk for v1

13. **Connection Pooling**: ✅ **RESOLVED**
   - **Decision**: Yes, pool of 5-10 HTTP connections per backend instance
   - **Rationale**: Performance optimization, efficient resource usage

14. **Streaming Responses**: ✅ **RESOLVED**
   - **Decision**: Not in v1 (full response only)
   - **Rationale**: Simpler implementation, JSON-RPC typically full responses

15. **Schema Validation**: ✅ **RESOLVED**
   - **Decision**: Strict validation for critical fields, lenient for optional fields
   - **Rationale**: Catch errors early, allow MCP Server schema evolution

### Nice-to-Have Clarifications

16. **Version Negotiation**: How does MCP Server handle version compatibility?

17. **Tool Change Notifications**: How does MCP Server notify of tool changes?

18. **Error Rate Threshold**: What error rate triggers alerts?

19. **Connection Down Alert**: How long before alerting on connection loss?

20. **Audit Retention**: How long to retain audit logs?

21. **Request Prioritization**: Should queued requests be prioritized?

22. **Request Expiration**: When should queued requests be discarded?

23. **Reconnection Limit**: Maximum reconnection attempts before giving up?

24. **Request Signing**: Is request signing/verification required?

25. **Circuit Breaker**: Should circuit breaker pattern be implemented?

26. **Health Check Interval**: How frequently to check MCP Server health?

---

## Execution Status

- [x] User description parsed
- [x] Key concepts extracted
- [x] Ambiguities marked (26 clarifications)
- [x] User scenarios defined
- [x] Requirements generated (70 functional, 27 non-functional)
- [x] Entities identified (6 key entities)
- [x] JSON-RPC examples documented
- [x] Security considerations outlined
- [ ] Review checklist passed (blocked on clarifications)

---

## Next Steps

1. **Obtain MCP Server documentation** - Critical for transport, auth, and methods
2. **User to provide clarifications** on the 26 marked items above
3. **Update specification** with clarified requirements
4. **Re-run review checklist** to ensure completeness
5. **Proceed to `/plan`** once all clarifications are resolved
6. **Consider `/adr`** for significant decisions (transport layer choice, authentication strategy, retry mechanism, connection management)

---

**Note**: This specification intentionally avoids technical implementation details (Python libraries, FastAPI decorators, connection pool implementations) as those decisions will be made during the `/plan` phase based on the constitution's architecture principles (FastAPI backend, async-first design, security-first approach, etc.).
