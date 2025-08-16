# MCP Server API Specification

## Overview

This document defines the comprehensive API specifications for Next-Generation MCP Server implementation, including protocol specifications, message formats, connection management, error handling, and security protocols.

## API Version

- **Version**: 2.0
- **Protocol**: JSON-RPC 2.0 over stdio/HTTP
- **Encoding**: UTF-8

## Base Specifications

### Protocol Headers

```json
{
  "jsonrpc": "2.0",
  "id": "unique-request-id",
  "method": "method_name",
  "params": {}
}
```

### Standard Response Format

```json
{
  "jsonrpc": "2.0",
  "id": "unique-request-id",
  "result": {},
  "error": {
    "code": -32000,
    "message": "Error description",
    "data": {}
  }
}
```

## Core MCP Server APIs

### 1. Server Initialization API

#### initialize
Establishes server capabilities and configuration.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "tools": {
        "listChanged": true
      },
      "resources": {
        "subscribe": true,
        "listChanged": true
      },
      "prompts": {
        "listChanged": true
      },
      "logging": {}
    },
    "clientInfo": {
      "name": "claude-code",
      "version": "1.0.0"
    }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "tools": {
        "listChanged": true
      },
      "resources": {
        "subscribe": true,
        "listChanged": true
      },
      "prompts": {
        "listChanged": true
      },
      "logging": {
        "level": "info"
      }
    },
    "serverInfo": {
      "name": "nextmcp-server",
      "version": "2.0.0"
    },
    "instructions": "Next-generation MCP server with enhanced capabilities"
  }
}
```

### 2. Tool Management API

#### tools/list
Lists available tools with enhanced metadata.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "name": "analyze_code",
        "description": "Analyze code structure and quality",
        "inputSchema": {
          "type": "object",
          "properties": {
            "path": {
              "type": "string",
              "description": "File or directory path to analyze"
            },
            "analysis_type": {
              "type": "string",
              "enum": ["structure", "quality", "performance", "security"],
              "description": "Type of analysis to perform"
            },
            "depth": {
              "type": "integer",
              "minimum": 1,
              "maximum": 10,
              "default": 3,
              "description": "Analysis depth level"
            }
          },
          "required": ["path"]
        },
        "metadata": {
          "category": "code_analysis",
          "tags": ["ast", "quality", "metrics"],
          "performance": {
            "avg_execution_time": "2.5s",
            "memory_usage": "moderate"
          },
          "version": "2.0.0",
          "author": "NEXTMCP Team",
          "documentation_url": "https://docs.nextmcp.dev/tools/analyze_code"
        }
      }
    ],
    "_meta": {
      "total": 1,
      "categories": ["code_analysis", "project_management", "documentation"],
      "version": "2.0.0"
    }
  }
}
```

#### tools/call
Execute a tool with enhanced error handling and streaming support.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "analyze_code",
    "arguments": {
      "path": "/project/src",
      "analysis_type": "quality",
      "depth": 5
    },
    "options": {
      "stream": false,
      "timeout": 30000,
      "priority": "normal"
    }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Code Analysis Results:\n\n## Quality Metrics\n- Maintainability Index: 85/100\n- Cyclomatic Complexity: Average 3.2\n- Technical Debt: 2.5 hours\n\n## Issues Found\n- 5 code smells detected\n- 2 security vulnerabilities\n- 12 optimization opportunities"
      }
    ],
    "isError": false,
    "metadata": {
      "execution_time": "2.1s",
      "files_analyzed": 47,
      "lines_processed": 12847,
      "timestamp": "2025-08-15T10:30:00Z"
    }
  }
}
```

### 3. Resource Management API

#### resources/list
Lists available resources with categorization.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "resources/list",
  "params": {
    "cursor": null,
    "filter": {
      "category": "project_files",
      "mimeType": "text/*"
    }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "resources": [
      {
        "uri": "file:///project/README.md",
        "name": "Project README",
        "description": "Main project documentation",
        "mimeType": "text/markdown",
        "metadata": {
          "category": "documentation",
          "size": 15420,
          "lastModified": "2025-08-15T09:15:00Z",
          "encoding": "utf-8",
          "checksum": "sha256:abc123..."
        }
      }
    ],
    "nextCursor": "next_page_token",
    "_meta": {
      "total": 156,
      "page_size": 50,
      "has_more": true
    }
  }
}
```

#### resources/read
Read resource content with caching support.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "resources/read",
  "params": {
    "uri": "file:///project/README.md",
    "options": {
      "encoding": "utf-8",
      "cache": true,
      "max_size": 1048576
    }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "contents": [
      {
        "uri": "file:///project/README.md",
        "mimeType": "text/markdown",
        "text": "# Project Title\n\nThis is the main project documentation...",
        "metadata": {
          "size": 15420,
          "encoding": "utf-8",
          "cached": true,
          "cache_hit": false
        }
      }
    ]
  }
}
```

### 4. Prompt Management API

#### prompts/list
Lists available prompts with categorization.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "method": "prompts/list",
  "params": {}
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "result": {
    "prompts": [
      {
        "name": "code_review",
        "description": "Comprehensive code review template",
        "arguments": [
          {
            "name": "file_path",
            "description": "Path to the file to review",
            "required": true
          },
          {
            "name": "focus_areas",
            "description": "Areas to focus on (security, performance, maintainability)",
            "required": false
          }
        ],
        "metadata": {
          "category": "code_quality",
          "tags": ["review", "quality", "best_practices"],
          "version": "1.2.0",
          "author": "NEXTMCP Team"
        }
      }
    ]
  }
}
```

#### prompts/get
Retrieve a specific prompt with arguments.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "method": "prompts/get",
  "params": {
    "name": "code_review",
    "arguments": {
      "file_path": "/project/src/main.py",
      "focus_areas": "security,performance"
    }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "result": {
    "description": "Code review for /project/src/main.py",
    "messages": [
      {
        "role": "user",
        "content": {
          "type": "text",
          "text": "Please review the following Python file focusing on security and performance:\n\nFile: /project/src/main.py\n\nPlease analyze:\n1. Security vulnerabilities\n2. Performance bottlenecks\n3. Code quality issues\n4. Best practice violations"
        }
      }
    ]
  }
}
```

## Connection Management API

### Connection Lifecycle

#### 1. Connection Establishment
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/connection/established",
  "params": {
    "connection_id": "conn_12345",
    "client_info": {
      "name": "claude-code",
      "version": "1.0.0"
    },
    "timestamp": "2025-08-15T10:00:00Z"
  }
}
```

#### 2. Connection Heartbeat
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/heartbeat",
  "params": {
    "connection_id": "conn_12345",
    "timestamp": "2025-08-15T10:05:00Z",
    "status": "healthy"
  }
}
```

#### 3. Connection Termination
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/connection/terminated",
  "params": {
    "connection_id": "conn_12345",
    "reason": "client_disconnect",
    "timestamp": "2025-08-15T10:30:00Z"
  }
}
```

## Error Handling Protocols

### Error Code Categories

| Code Range | Category | Description |
|------------|----------|-------------|
| -32000 to -32099 | Server Errors | Internal server errors |
| -32100 to -32199 | Tool Errors | Tool execution errors |
| -32200 to -32299 | Resource Errors | Resource access errors |
| -32300 to -32399 | Authentication Errors | Security and auth errors |
| -32400 to -32499 | Validation Errors | Input validation errors |

### Standard Error Format

```json
{
  "jsonrpc": "2.0",
  "id": "request_id",
  "error": {
    "code": -32001,
    "message": "Internal server error",
    "data": {
      "error_id": "err_12345",
      "timestamp": "2025-08-15T10:00:00Z",
      "details": {
        "component": "tool_executor",
        "operation": "analyze_code",
        "cause": "Memory allocation failed"
      },
      "recovery_suggestions": [
        "Retry the operation",
        "Reduce analysis depth",
        "Contact administrator"
      ],
      "support_info": {
        "trace_id": "trace_67890",
        "session_id": "session_abcde"
      }
    }
  }
}
```

### Common Error Scenarios

#### Tool Execution Timeout
```json
{
  "error": {
    "code": -32101,
    "message": "Tool execution timeout",
    "data": {
      "tool_name": "analyze_code",
      "timeout_duration": "30s",
      "execution_time": "32s",
      "recovery_suggestions": [
        "Increase timeout value",
        "Reduce input size",
        "Split operation into smaller chunks"
      ]
    }
  }
}
```

#### Resource Not Found
```json
{
  "error": {
    "code": -32201,
    "message": "Resource not found",
    "data": {
      "resource_uri": "file:///nonexistent.txt",
      "recovery_suggestions": [
        "Check file path",
        "Verify file permissions",
        "Ensure file exists"
      ]
    }
  }
}
```

## Authentication and Security

### Authentication Protocols

#### 1. API Key Authentication
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "auth": {
      "type": "api_key",
      "api_key": "mcp_sk_1234567890abcdef",
      "scope": ["tools", "resources", "prompts"]
    }
  }
}
```

#### 2. JWT Token Authentication
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "auth": {
      "type": "jwt",
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "refresh_token": "refresh_token_here"
    }
  }
}
```

### Security Headers

All requests should include security headers:

```json
{
  "headers": {
    "X-MCP-Version": "2.0",
    "X-Request-ID": "req_12345",
    "X-Client-ID": "claude-code-1.0",
    "Authorization": "Bearer token_or_key",
    "X-Timestamp": "2025-08-15T10:00:00Z"
  }
}
```

### Rate Limiting

#### Rate Limit Headers
```json
{
  "headers": {
    "X-RateLimit-Limit": "1000",
    "X-RateLimit-Remaining": "999",
    "X-RateLimit-Reset": "1692095400",
    "X-RateLimit-Window": "3600"
  }
}
```

#### Rate Limit Exceeded Response
```json
{
  "error": {
    "code": -32301,
    "message": "Rate limit exceeded",
    "data": {
      "limit": 1000,
      "window": 3600,
      "retry_after": 300,
      "recovery_suggestions": [
        "Wait before retrying",
        "Implement exponential backoff",
        "Contact support for limit increase"
      ]
    }
  }
}
```

## Performance and Optimization

### Caching Mechanisms

#### Resource Caching
```json
{
  "method": "resources/read",
  "params": {
    "uri": "file:///large_file.json",
    "cache_policy": {
      "enabled": true,
      "ttl": 300,
      "strategy": "memory_first"
    }
  }
}
```

#### Tool Result Caching
```json
{
  "method": "tools/call",
  "params": {
    "name": "analyze_code",
    "arguments": {...},
    "cache_policy": {
      "enabled": true,
      "key": "custom_cache_key",
      "ttl": 600
    }
  }
}
```

### Streaming Support

#### Streaming Tool Results
```json
{
  "method": "tools/call",
  "params": {
    "name": "long_running_analysis",
    "arguments": {...},
    "stream": true
  }
}
```

#### Streaming Response Format
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/tools/stream",
  "params": {
    "request_id": "req_123",
    "chunk": {
      "type": "progress",
      "data": {
        "progress": 0.45,
        "message": "Analyzing file 23 of 50..."
      }
    }
  }
}
```

## Notification System

### Server-to-Client Notifications

#### Resource Changed
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/resources/list_changed",
  "params": {
    "changes": [
      {
        "type": "added",
        "uri": "file:///new_file.py",
        "timestamp": "2025-08-15T10:05:00Z"
      }
    ]
  }
}
```

#### Tool List Updated
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/tools/list_changed",
  "params": {
    "changes": [
      {
        "type": "updated",
        "tool_name": "analyze_code",
        "version": "2.1.0",
        "timestamp": "2025-08-15T10:05:00Z"
      }
    ]
  }
}
```

## Logging and Observability

### Log Levels
- **TRACE**: Detailed diagnostic information
- **DEBUG**: General diagnostic information
- **INFO**: General information about operations
- **WARN**: Warning conditions
- **ERROR**: Error conditions
- **FATAL**: Fatal error conditions

### Log Message Format
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/message",
  "params": {
    "level": "info",
    "logger": "mcp.tools.analyze_code",
    "message": "Code analysis completed successfully",
    "data": {
      "request_id": "req_123",
      "execution_time": "2.1s",
      "files_processed": 47
    },
    "timestamp": "2025-08-15T10:05:00Z"
  }
}
```

## Protocol Extensions

### Custom Methods

The protocol supports custom methods with namespace prefixes:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "nextmcp/project/analyze",
  "params": {
    "project_path": "/path/to/project",
    "analysis_config": {
      "include_dependencies": true,
      "depth": 5
    }
  }
}
```

### Capability Negotiation

Extended capabilities can be negotiated during initialization:

```json
{
  "capabilities": {
    "experimental": {
      "streaming": true,
      "caching": true,
      "custom_methods": ["nextmcp/*"]
    }
  }
}
```

## Version Compatibility

### Version Matrix

| Client Version | Server Version | Compatibility |
|---------------|----------------|---------------|
| 1.0.x | 2.0.x | Full |
| 1.1.x | 2.0.x | Full |
| 2.0.x | 2.0.x | Full |
| 1.0.x | 2.1.x | Backward Compatible |

### Feature Detection

```json
{
  "method": "capabilities/check",
  "params": {
    "features": ["streaming", "caching", "jwt_auth"]
  }
}
```

Response:
```json
{
  "result": {
    "supported": ["streaming", "caching"],
    "unsupported": ["jwt_auth"],
    "version_required": {
      "jwt_auth": "2.1.0"
    }
  }
}
```

---

This comprehensive API specification provides the foundation for implementing and integrating with the Next-Generation MCP Server system, ensuring robust, scalable, and secure operations.