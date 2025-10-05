---
id: PHR-0005
title: Secure JSON-RPC MCP Communication Specification
stage: specification
date: 2025-01-10T00:00:00Z
surface: cli
model: claude-3.7-sonnet
feature: json-rpc-mcp
branch: 004-json-rpc-mcp
user: BILAL
command: /specify
labels: [specification, json-rpc, mcp, protocol, security, communication]
links:
  spec: specs/json-rpc-mcp/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - path: specs/json-rpc-mcp/spec.md
    status: created
    type: specification
  - path: specs/json-rpc-mcp/prompts/
    status: created
    type: directory
tests:
  - category: none
    status: n/a
---

## Prompt

/specify - secure json-RPC use in this project to interact with MCP Server

## Response snapshot

Created comprehensive feature specification for secure JSON-RPC 2.0 protocol implementation to communicate with MCP Server.

### Feature Overview

**Primary Goal**: Implement secure, reliable JSON-RPC 2.0 protocol for backend communication with Xero MCP Server, enabling tool discovery, invocation, error handling, and maintaining robust authenticated connections.

**Key Capability**: This is the **infrastructure layer** that enables Feature 003 (Xero Integration) to communicate with the MCP Server securely and reliably.

### Core Capabilities Specified

1. **JSON-RPC 2.0 Protocol Implementation**
   - Strict compliance with JSON-RPC 2.0 specification
   - Request construction (jsonrpc, method, params, id)
   - Response validation (result or error)
   - Unique request ID generation (UUID)
   - Request/response matching
   - Error code handling (-32700 to -32603, app-specific)
   - Notification support (optional)
   - Batch request support (optional)

2. **MCP Server Connection Management**
   - Connection establishment on startup
   - Persistent connection maintenance
   - Authentication handshake
   - Connection failure detection
   - Automatic reconnection with exponential backoff
   - Graceful shutdown with in-flight request completion
   - Health monitoring

3. **Tool Discovery and Management**
   - `tools/list` JSON-RPC method invocation
   - Tool definition parsing and caching
   - Schema validation for tool parameters
   - Tool metadata provisioning to LLM
   - Tool refresh on changes

4. **Tool Invocation**
   - JSON-RPC request construction for tools
   - Parameter validation against schemas
   - Authentication token inclusion
   - Timeout handling
   - Concurrent request support
   - Result extraction
   - Error extraction and translation

5. **Error Handling and Recovery**
   - Error categorization by JSON-RPC code
   - User-friendly error translation
   - Comprehensive error logging
   - Retry logic for transient errors
   - No retry for client errors
   - Exponential backoff for retries
   - Malformed response handling
   - Request ID mismatch detection

6. **Security**
   - TLS/SSL encryption in transit
   - Certificate validation
   - Secure authentication
   - Credential sanitization in logs
   - Injection attack prevention
   - Response validation
   - Rate limiting
   - Comprehensive audit logging

7. **Request Management**
   - Request queuing during outages
   - Queue size limits
   - Request prioritization
   - Lifecycle tracking (pending, sent, completed, failed, timeout)
   - Stale request cancellation

8. **Monitoring and Observability**
   - Request/response logging
   - Performance metrics tracking
   - Event emission for monitoring
   - Health check endpoint
   - Error rate alerting
   - Connection status alerting

### Requirements Generated

**70 Functional Requirements** covering:

- **JSON-RPC Protocol Implementation** (FR-001 to FR-010)
  - JSON-RPC 2.0 compliance
  - Request structure (jsonrpc, method, params, id)
  - Unique ID generation
  - Positional and named parameter support
  - Response validation
  - Request/response matching
  - Standard error code handling
  - Notification support
  - Batch request support
  - Invalid response rejection

- **MCP Server Connection Management** (FR-011 to FR-019)
  - Connection establishment
  - Transport support (HTTP/WebSocket/stdio)
  - Authentication handshake
  - Persistent connection maintenance
  - Failure detection
  - Exponential backoff reconnection
  - Maximum attempt limits
  - Graceful shutdown
  - In-flight request completion

- **Tool Discovery and Management** (FR-020 to FR-024)
  - `tools/list` invocation
  - Tool definition caching
  - Definition validation
  - Tool refresh mechanism
  - LLM provisioning

- **Tool Invocation** (FR-025 to FR-033)
  - Request construction
  - Parameter schema validation
  - Authentication token inclusion
  - Request sending and awaiting
  - Timeout implementation
  - Timeout handling
  - Concurrent invocation support
  - Result extraction
  - Error extraction

- **Error Handling and Recovery** (FR-034 to FR-042)
  - Error categorization by code
  - User-friendly translation
  - Comprehensive logging
  - Transient error retry
  - Client error no-retry
  - Exponential backoff
  - Retry attempt limits
  - Malformed JSON handling
  - ID mismatch handling

- **Security Requirements** (FR-043 to FR-051)
  - TLS/SSL encryption
  - Certificate validation
  - Secure authentication
  - No plain text credential logging
  - Request sanitization
  - Response validation
  - Rate limiting
  - Audit logging
  - Sensitive data redaction

- **Request Management** (FR-052 to FR-057)
  - Request queuing
  - Queue size limits
  - Request prioritization
  - Lifecycle tracking
  - Status visibility
  - Stale request cancellation

- **Response Processing** (FR-058 to FR-063)
  - Safe JSON parsing
  - Structure validation
  - Schema validation
  - Large payload handling
  - UTF-8 decoding
  - Metadata extraction

- **Monitoring and Observability** (FR-064 to FR-070)
  - Request logging
  - Response logging
  - Metrics tracking
  - Event emission
  - Health check endpoint
  - Error rate alerting
  - Connection down alerting

**27 Non-Functional Requirements** covering:
- Performance (serialization <50ms, deserialization <50ms, matching <10ms, 100+ concurrent)
- Reliability (99.9% correctness, 95% transient retry success, 5s failure detection, 30s recovery)
- Security (TLS 1.2+, credential rotation, OWASP Top 10, tamper-proof logs, vulnerability scanning)
- Maintainability (decoupled implementation, easy switching, clear errors, documentation)
- Scalability (horizontal scaling, connection pooling, load handling)
- Compatibility (JSON-RPC 2.0 strict, MCP spec compliance, version negotiation, backward compatibility)

### Key Entities Identified

1. **JSON-RPC Request** - Outbound request with ID, method, params, status, retry count
2. **JSON-RPC Response** - Inbound response with ID, result/error, timestamp, execution time
3. **MCP Connection** - Connection state, authentication, status, tools cache, reconnect count
4. **Tool Definition** - Tool metadata with name, description, schemas, permissions
5. **Request Queue** - Pending requests during outages with size limits and priorities
6. **Audit Log Entry** - Request/response records for compliance

### JSON-RPC Message Examples

**Tool Discovery Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/list",
  "params": {},
  "id": "req_123e4567..."
}
```

**Tool Discovery Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "tools": [
      {
        "name": "get_invoices",
        "description": "Retrieve invoices from Xero",
        "inputSchema": { ... }
      }
    ]
  },
  "id": "req_123e4567..."
}
```

**Tool Invocation Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "get_invoices",
    "arguments": { "status": "AUTHORISED" }
  },
  "id": "req_987fcdeb..."
}
```

**Error Response:**
```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32602,
    "message": "Invalid params: status must be...",
    "data": { "field": "status" }
  },
  "id": "req_987fcdeb..."
}
```

### Critical Clarifications Needed (26 Total)

**Blocking Clarifications:**

1. **Transport Layer**: HTTP/HTTPS, WebSocket, stdio, or other?
   - **Critical**: Need MCP Server connection documentation
   - Affects connection management implementation

2. **Authentication Mechanism**: API key, OAuth bearer token, mutual TLS, or JSON-RPC auth?
   - **Critical**: Need MCP Server authentication documentation
   - Affects security implementation

3. **MCP Methods**: Exact JSON-RPC methods supported?
   - **Critical**: Need complete method list (initialize, tools/list, tools/call, etc.)
   - Are standard MCP methods used?

4. **Timeout Values**: Appropriate timeouts for operations?
   - **Recommendation**: 30s standard, 60s complex, 5s health checks

**Important Clarifications:**

5. Batch request support?
6. Notification support (one-way messages)?
7. Maximum payload size limits?
8. Concurrent request limits?
9. TLS version and certificate validation rules?
10. Rate limiting values?
11. Maximum retry attempts and backoff strategy?
12. Request queue persistence across restarts?
13. Connection pooling needed?
14. Streaming response support?
15. Response schema validation strictness?

**Nice-to-Have:**

16. Version negotiation mechanism?
17. Tool change notification mechanism?
18. Error rate alert threshold?
19. Connection down alert timing?
20. Audit log retention period?
21. Request prioritization strategy?
22. Request expiration timing?
23. Maximum reconnection attempts?
24. Request signing requirement?
25. Circuit breaker pattern?
26. Health check interval?

### System Integration Journey

**Connection Lifecycle:**
1. Backend starts → Connects to MCP Server
2. Authentication handshake
3. Tool discovery via `tools/list`
4. Cache tool definitions
5. Ready for tool invocations

**Tool Invocation Flow:**
1. LLM selects tool
2. System constructs JSON-RPC request
3. Validates parameters against schema
4. Sends request with unique ID
5. Waits for response (with timeout)
6. Matches response by ID
7. Extracts result or error
8. Returns to LLM

**Error Recovery:**
1. Detects connection failure
2. Queues pending requests
3. Attempts reconnection (exponential backoff)
4. Re-authenticates on reconnect
5. Retries queued requests
6. Notifies users of disruption/recovery

### Acceptance Scenarios

Defined 10 primary acceptance scenarios covering:
1. Connection establishment and tool discovery
2. Valid JSON-RPC request/response
3. Tool invocation with valid parameters
4. Invalid parameter error response
5. Connection loss and reconnection
6. Request timeout handling
7. Concurrent request handling
8. Malformed response handling
9. Authentication expiration and re-auth
10. Graceful shutdown with in-flight requests

### Edge Cases Identified

- Wrong request ID in response
- Payload size exceeds limits
- Slow but within-timeout responses
- Simultaneous requests to same tool
- Server notifications (one-way messages)
- Intermittent network connectivity
- MCP Server version changes
- Special characters and encoding
- Circular references in data
- Partial success in batch requests
- Resource exhaustion
- Streaming large datasets

### Security Considerations

**Authentication Options:**
1. API Key in Headers
2. OAuth 2.0 Bearer Token
3. Mutual TLS (client certificates)
4. JSON-RPC Auth Method

[NEEDS CLARIFICATION: Which method does MCP Server require?]

**Data Protection:**
- TLS 1.2+ encryption
- Input validation and sanitization
- Sensitive data redaction from logs
- Request signing to prevent tampering
- Rate limiting for DoS prevention
- Comprehensive audit logging

**Error Information Disclosure:**
- No internal details in error messages
- Generic errors to client, detailed to logs
- Sanitize stack traces
- Validate errors to prevent leakage

### Dependencies

**Critical Dependencies:**
- JSON-RPC 2.0 specification compliance
- Model Context Protocol (MCP) specification
- MCP Server availability and configuration
- Network connectivity
- TLS/SSL certificates
- Authentication mechanism support

**Key Assumptions:**
- MCP Server implements JSON-RPC 2.0 correctly
- Reliable hosting infrastructure
- Reasonable network latency (<100ms)
- Concurrent connection support
- Reasonable payload size limits
- Standard tool definition format

### Design Principles Applied

Aligned with constitution:
- ✅ **Backend Excellence with FastAPI**: Async-first JSON-RPC client
- ✅ **Security-First**: TLS encryption, authentication, audit logging
- ✅ **Performance Standards**: Response time targets defined
- ✅ **Observability**: Structured logging, metrics, monitoring
- ✅ **Error Handling**: Graceful degradation, clear messages
- ✅ **Test-First**: Testable requirements for protocol implementation
- ✅ **No Implementation Details**: Avoided library choices, kept protocol-focused

### Out of Scope

- Building/hosting MCP Server
- Modifying JSON-RPC/MCP specs
- Custom JSON-RPC extensions
- JSON-RPC 1.0 or legacy versions
- MCP Server discovery
- Load balancing between multiple servers
- Circuit breaker pattern (future iteration)
- Non-JSON-RPC protocols (GraphQL, gRPC)

### Relationship to Other Features

This feature is **foundational infrastructure** for:
- **Feature 003**: Xero Integration (uses JSON-RPC client)
- **Feature 002**: Chatbot Interface (receives results via this layer)
- **Feature 001**: OAuth Authentication (provides tokens for MCP auth)

**Architecture Layer**: Backend → JSON-RPC Client → MCP Server → Xero API

## Outcome

- ✅ Impact: Comprehensive secure JSON-RPC communication specification with 70 functional requirements, 27 non-functional requirements, 10 acceptance scenarios, and 26 clarifications identified
- 🧪 Tests: No tests required for specification phase (tests will be defined in /tasks phase for protocol compliance)
- 📁 Files: Created `specs/json-rpc-mcp/spec.md` (32KB), established feature-specific prompts directory
- 🔁 Next prompts:
  - **CRITICAL**: Obtain MCP Server documentation (transport, authentication, methods)
  - User provides clarifications on 26 marked items (especially: transport layer, auth mechanism, MCP methods, timeouts)
  - `/plan` after clarifications resolved to design technical architecture
  - Consider `/adr` for transport layer selection, authentication strategy, retry mechanism, connection management pattern, error handling approach
- 🧠 Reflection: This specification defines the **critical communication layer** between the application and MCP Server. JSON-RPC 2.0 provides standard request/response protocol, while MCP provides tool abstraction. Key architectural decisions needed: transport layer (likely HTTP or WebSocket), authentication mechanism, and timeout strategies. Strong emphasis on security (TLS, auth, audit), reliability (retry, reconnect, queue), and observability (logging, metrics, health). This infrastructure enables all Xero operations in Feature 003. Specification is protocol-focused and implementation-agnostic. Need actual MCP Server documentation to finalize transport and authentication details. Ready for clarification before architectural planning.
