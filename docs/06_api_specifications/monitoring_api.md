# Monitoring API Specification

## Overview

This document defines the comprehensive monitoring and observability APIs for the Next-Generation MCP Server, including Prometheus metrics, health checks, performance monitoring, log aggregation, and alert management.

## API Version

- **Version**: 2.0
- **Base Path**: `/api/v2/monitoring`
- **Protocol**: HTTP/REST + WebSocket for streaming
- **Authentication**: Bearer Token / API Key

## Core Monitoring APIs

### 1. Health Check API

#### GET /health
Basic health check endpoint.

**Request:**
```http
GET /api/v2/monitoring/health
Accept: application/json
Authorization: Bearer <token>
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-08-15T10:00:00Z",
  "version": "2.0.0",
  "uptime": "72h30m45s",
  "checks": {
    "database": {
      "status": "healthy",
      "latency": "2.3ms",
      "last_check": "2025-08-15T09:59:55Z"
    },
    "memory": {
      "status": "healthy",
      "usage": "45%",
      "available": "8.2GB"
    },
    "disk": {
      "status": "warning",
      "usage": "78%",
      "available": "120GB",
      "threshold": "80%"
    },
    "external_services": {
      "status": "healthy",
      "services": {
        "prometheus": "healthy",
        "elasticsearch": "healthy",
        "redis": "degraded"
      }
    }
  }
}
```

#### GET /health/detailed
Comprehensive health check with detailed diagnostics.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-08-15T10:00:00Z",
  "system": {
    "cpu": {
      "usage_percent": 23.4,
      "load_average": [0.8, 1.2, 1.4],
      "cores": 8
    },
    "memory": {
      "total": "16GB",
      "used": "7.2GB",
      "available": "8.8GB",
      "swap": {
        "total": "4GB",
        "used": "0.5GB"
      }
    },
    "disk": {
      "root": {
        "total": "500GB",
        "used": "390GB",
        "available": "110GB",
        "usage_percent": 78
      },
      "logs": {
        "total": "100GB",
        "used": "45GB",
        "available": "55GB",
        "usage_percent": 45
      }
    },
    "network": {
      "connections": {
        "active": 1247,
        "idle": 234,
        "waiting": 12
      },
      "throughput": {
        "ingress_mbps": 145.3,
        "egress_mbps": 89.7
      }
    }
  },
  "services": {
    "mcp_server": {
      "status": "healthy",
      "connections": 47,
      "tools_executed": 1234,
      "average_response_time": "245ms"
    },
    "tool_executor": {
      "status": "healthy",
      "queue_size": 3,
      "processing": 2,
      "success_rate": "98.7%"
    },
    "cache": {
      "status": "healthy",
      "hit_rate": "87.3%",
      "size": "512MB",
      "evictions": 45
    }
  }
}
```

#### GET /health/readiness
Kubernetes-style readiness probe.

**Response:**
```json
{
  "ready": true,
  "timestamp": "2025-08-15T10:00:00Z",
  "checks": {
    "database_connection": true,
    "cache_available": true,
    "external_apis": true,
    "configuration_loaded": true
  }
}
```

#### GET /health/liveness
Kubernetes-style liveness probe.

**Response:**
```json
{
  "alive": true,
  "timestamp": "2025-08-15T10:00:00Z",
  "pid": 12345,
  "uptime": "72h30m45s"
}
```

### 2. Prometheus Metrics API

#### GET /metrics
Prometheus-compatible metrics endpoint.

**Request:**
```http
GET /api/v2/monitoring/metrics
Accept: text/plain
Authorization: Bearer <token>
```

**Response:**
```prometheus
# HELP mcp_server_requests_total Total number of MCP requests processed
# TYPE mcp_server_requests_total counter
mcp_server_requests_total{method="tools/call",status="success"} 1234
mcp_server_requests_total{method="tools/call",status="error"} 23
mcp_server_requests_total{method="resources/read",status="success"} 567
mcp_server_requests_total{method="resources/read",status="error"} 8

# HELP mcp_server_request_duration_seconds Request duration in seconds
# TYPE mcp_server_request_duration_seconds histogram
mcp_server_request_duration_seconds_bucket{method="tools/call",le="0.1"} 456
mcp_server_request_duration_seconds_bucket{method="tools/call",le="0.5"} 789
mcp_server_request_duration_seconds_bucket{method="tools/call",le="1.0"} 1100
mcp_server_request_duration_seconds_bucket{method="tools/call",le="5.0"} 1234
mcp_server_request_duration_seconds_bucket{method="tools/call",le="+Inf"} 1257
mcp_server_request_duration_seconds_sum{method="tools/call"} 456.78
mcp_server_request_duration_seconds_count{method="tools/call"} 1257

# HELP mcp_server_active_connections Current number of active connections
# TYPE mcp_server_active_connections gauge
mcp_server_active_connections 47

# HELP mcp_tool_executions_total Total number of tool executions
# TYPE mcp_tool_executions_total counter
mcp_tool_executions_total{tool="analyze_code",status="success"} 456
mcp_tool_executions_total{tool="analyze_code",status="error"} 12
mcp_tool_executions_total{tool="refactor_code",status="success"} 234

# HELP mcp_tool_execution_duration_seconds Tool execution duration
# TYPE mcp_tool_execution_duration_seconds histogram
mcp_tool_execution_duration_seconds_bucket{tool="analyze_code",le="1.0"} 123
mcp_tool_execution_duration_seconds_bucket{tool="analyze_code",le="5.0"} 345
mcp_tool_execution_duration_seconds_bucket{tool="analyze_code",le="10.0"} 456
mcp_tool_execution_duration_seconds_bucket{tool="analyze_code",le="+Inf"} 468

# HELP mcp_cache_operations_total Cache operations
# TYPE mcp_cache_operations_total counter
mcp_cache_operations_total{operation="hit"} 2345
mcp_cache_operations_total{operation="miss"} 432
mcp_cache_operations_total{operation="eviction"} 45

# HELP mcp_memory_usage_bytes Current memory usage in bytes
# TYPE mcp_memory_usage_bytes gauge
mcp_memory_usage_bytes{type="heap"} 134217728
mcp_memory_usage_bytes{type="stack"} 8388608
mcp_memory_usage_bytes{type="cache"} 536870912

# HELP mcp_error_total Total number of errors by category
# TYPE mcp_error_total counter
mcp_error_total{category="tool_execution",severity="error"} 23
mcp_error_total{category="resource_access",severity="warning"} 45
mcp_error_total{category="authentication",severity="error"} 2
```

#### GET /metrics/custom
Custom metrics with filtering and aggregation.

**Request:**
```http
GET /api/v2/monitoring/metrics/custom?filter=mcp_tool_*&window=5m
```

**Response:**
```json
{
  "metrics": [
    {
      "name": "mcp_tool_success_rate",
      "type": "gauge",
      "value": 98.7,
      "unit": "percent",
      "timestamp": "2025-08-15T10:00:00Z",
      "labels": {
        "tool": "analyze_code"
      }
    },
    {
      "name": "mcp_tool_avg_duration",
      "type": "gauge",
      "value": 2.45,
      "unit": "seconds",
      "timestamp": "2025-08-15T10:00:00Z",
      "labels": {
        "tool": "analyze_code"
      }
    }
  ],
  "window": {
    "start": "2025-08-15T09:55:00Z",
    "end": "2025-08-15T10:00:00Z",
    "duration": "5m"
  }
}
```

### 3. Performance Monitoring API

#### GET /performance/overview
System performance overview.

**Response:**
```json
{
  "timestamp": "2025-08-15T10:00:00Z",
  "performance": {
    "throughput": {
      "requests_per_second": 45.7,
      "tools_per_second": 12.3,
      "resources_per_second": 8.9
    },
    "latency": {
      "p50": 89,
      "p95": 234,
      "p99": 567,
      "p99_9": 1234,
      "unit": "milliseconds"
    },
    "errors": {
      "error_rate": 1.3,
      "timeout_rate": 0.2,
      "unit": "percent"
    },
    "resources": {
      "cpu_usage": 23.4,
      "memory_usage": 45.2,
      "disk_io": {
        "read_mbps": 15.6,
        "write_mbps": 8.9
      },
      "network_io": {
        "ingress_mbps": 145.3,
        "egress_mbps": 89.7
      }
    }
  },
  "top_consumers": {
    "tools": [
      {
        "name": "analyze_code",
        "calls": 456,
        "avg_duration": 2.45,
        "cpu_usage": 15.2
      },
      {
        "name": "refactor_code",
        "calls": 234,
        "avg_duration": 5.67,
        "cpu_usage": 8.9
      }
    ],
    "clients": [
      {
        "client_id": "claude-code-session-123",
        "requests": 89,
        "data_transferred": "45MB"
      }
    ]
  }
}
```

#### GET /performance/trends
Historical performance trends.

**Request:**
```http
GET /api/v2/monitoring/performance/trends?period=24h&interval=1h
```

**Response:**
```json
{
  "period": "24h",
  "interval": "1h",
  "data_points": [
    {
      "timestamp": "2025-08-14T10:00:00Z",
      "throughput": 42.3,
      "latency_p95": 245,
      "error_rate": 1.1,
      "cpu_usage": 21.5,
      "memory_usage": 43.2
    },
    {
      "timestamp": "2025-08-14T11:00:00Z",
      "throughput": 45.7,
      "latency_p95": 234,
      "error_rate": 1.3,
      "cpu_usage": 23.4,
      "memory_usage": 45.2
    }
  ],
  "summary": {
    "avg_throughput": 44.2,
    "max_latency_p95": 456,
    "min_error_rate": 0.8,
    "peak_cpu": 34.5,
    "peak_memory": 52.1
  }
}
```

#### POST /performance/benchmark
Run performance benchmarks.

**Request:**
```json
{
  "benchmark": {
    "type": "load_test",
    "duration": "5m",
    "concurrent_requests": 50,
    "ramp_up_time": "30s",
    "target_endpoints": [
      "tools/call",
      "resources/read"
    ],
    "payload": {
      "tool_name": "analyze_code",
      "resource_uri": "file:///test/file.py"
    }
  }
}
```

**Response:**
```json
{
  "benchmark_id": "bench_12345",
  "status": "running",
  "started_at": "2025-08-15T10:00:00Z",
  "estimated_completion": "2025-08-15T10:05:30Z",
  "progress": {
    "completed_requests": 1234,
    "total_requests": 5000,
    "current_rps": 45.7,
    "errors": 12
  }
}
```

#### GET /performance/benchmark/{id}
Get benchmark results.

**Response:**
```json
{
  "benchmark_id": "bench_12345",
  "status": "completed",
  "started_at": "2025-08-15T10:00:00Z",
  "completed_at": "2025-08-15T10:05:30Z",
  "results": {
    "summary": {
      "total_requests": 5000,
      "successful_requests": 4988,
      "failed_requests": 12,
      "success_rate": 99.76,
      "average_rps": 15.15,
      "peak_rps": 52.3
    },
    "latency": {
      "min": 12,
      "max": 1234,
      "avg": 89.5,
      "p50": 76,
      "p95": 234,
      "p99": 567,
      "unit": "milliseconds"
    },
    "errors": [
      {
        "error_code": -32101,
        "error_message": "Tool execution timeout",
        "count": 8,
        "percentage": 0.16
      },
      {
        "error_code": -32201,
        "error_message": "Resource not found",
        "count": 4,
        "percentage": 0.08
      }
    ]
  }
}
```

### 4. Log Aggregation API

#### GET /logs
Query and retrieve logs.

**Request:**
```http
GET /api/v2/monitoring/logs?level=error&since=1h&limit=100&follow=false
```

**Response:**
```json
{
  "logs": [
    {
      "timestamp": "2025-08-15T10:00:00.123Z",
      "level": "error",
      "logger": "mcp.tools.analyze_code",
      "message": "Failed to analyze file: permission denied",
      "fields": {
        "request_id": "req_123",
        "tool_name": "analyze_code",
        "file_path": "/protected/file.py",
        "error_code": -32201,
        "client_id": "claude-code-session-456"
      },
      "stack_trace": "Exception in thread \"main\"...",
      "context": {
        "session_id": "session_789",
        "user_id": "user_abc",
        "correlation_id": "corr_def"
      }
    }
  ],
  "pagination": {
    "total": 1234,
    "limit": 100,
    "offset": 0,
    "has_more": true,
    "next_cursor": "cursor_ghi"
  },
  "query": {
    "level": "error",
    "since": "1h",
    "until": "now"
  }
}
```

#### GET /logs/stream
WebSocket endpoint for real-time log streaming.

**WebSocket Connection:**
```javascript
const ws = new WebSocket('ws://server/api/v2/monitoring/logs/stream?level=info&follow=true');

ws.onmessage = function(event) {
  const log = JSON.parse(event.data);
  console.log(log);
};
```

**Streamed Log Format:**
```json
{
  "type": "log",
  "timestamp": "2025-08-15T10:00:00.123Z",
  "level": "info",
  "logger": "mcp.server",
  "message": "Tool execution completed successfully",
  "fields": {
    "request_id": "req_124",
    "tool_name": "analyze_code",
    "duration": "2.45s",
    "files_processed": 47
  }
}
```

#### POST /logs/query
Advanced log querying with filters.

**Request:**
```json
{
  "query": {
    "time_range": {
      "start": "2025-08-15T09:00:00Z",
      "end": "2025-08-15T10:00:00Z"
    },
    "filters": [
      {
        "field": "level",
        "operator": "in",
        "values": ["error", "warning"]
      },
      {
        "field": "logger",
        "operator": "contains",
        "value": "tool"
      },
      {
        "field": "fields.client_id",
        "operator": "equals",
        "value": "claude-code-session-123"
      }
    ],
    "search": {
      "query": "timeout OR permission",
      "fields": ["message", "stack_trace"]
    },
    "aggregations": {
      "error_count_by_tool": {
        "type": "terms",
        "field": "fields.tool_name",
        "size": 10
      },
      "error_timeline": {
        "type": "date_histogram",
        "field": "timestamp",
        "interval": "5m"
      }
    }
  },
  "pagination": {
    "limit": 100,
    "offset": 0
  },
  "sort": [
    {
      "field": "timestamp",
      "order": "desc"
    }
  ]
}
```

**Response:**
```json
{
  "hits": {
    "total": 456,
    "logs": [...],
    "max_score": 1.0
  },
  "aggregations": {
    "error_count_by_tool": {
      "buckets": [
        {
          "key": "analyze_code",
          "doc_count": 23
        },
        {
          "key": "refactor_code",
          "doc_count": 12
        }
      ]
    },
    "error_timeline": {
      "buckets": [
        {
          "key": "2025-08-15T09:00:00Z",
          "doc_count": 5
        },
        {
          "key": "2025-08-15T09:05:00Z",
          "doc_count": 8
        }
      ]
    }
  }
}
```

### 5. Alert Management API

#### GET /alerts
List active alerts.

**Response:**
```json
{
  "alerts": [
    {
      "id": "alert_123",
      "name": "High Error Rate",
      "status": "firing",
      "severity": "critical",
      "created_at": "2025-08-15T09:45:00Z",
      "updated_at": "2025-08-15T09:58:00Z",
      "description": "Error rate exceeded 5% threshold",
      "conditions": {
        "metric": "mcp_error_rate",
        "threshold": 5.0,
        "current_value": 7.8,
        "duration": "5m"
      },
      "labels": {
        "service": "mcp-server",
        "environment": "production",
        "team": "platform"
      },
      "annotations": {
        "summary": "MCP Server error rate is critically high",
        "description": "The error rate has been above 5% for more than 5 minutes",
        "runbook_url": "https://docs.company.com/runbooks/mcp-server-errors"
      }
    }
  ],
  "summary": {
    "total": 3,
    "by_severity": {
      "critical": 1,
      "warning": 2,
      "info": 0
    },
    "by_status": {
      "firing": 2,
      "resolved": 1
    }
  }
}
```

#### POST /alerts
Create custom alert rule.

**Request:**
```json
{
  "alert_rule": {
    "name": "Tool Execution Timeout",
    "description": "Alert when tool execution time exceeds threshold",
    "conditions": [
      {
        "metric": "mcp_tool_execution_duration_seconds",
        "aggregation": "p95",
        "operator": ">",
        "threshold": 10.0,
        "duration": "2m"
      }
    ],
    "severity": "warning",
    "labels": {
      "service": "mcp-server",
      "category": "performance"
    },
    "notifications": [
      {
        "type": "webhook",
        "url": "https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX",
        "headers": {
          "Content-Type": "application/json"
        }
      },
      {
        "type": "email",
        "recipients": ["oncall@company.com"]
      }
    ],
    "throttle": {
      "duration": "30m",
      "max_notifications": 3
    }
  }
}
```

**Response:**
```json
{
  "id": "rule_456",
  "name": "Tool Execution Timeout",
  "status": "active",
  "created_at": "2025-08-15T10:00:00Z",
  "next_evaluation": "2025-08-15T10:02:00Z"
}
```

#### PUT /alerts/{id}/resolve
Resolve an active alert.

**Request:**
```json
{
  "resolution": {
    "resolved_by": "user_123",
    "reason": "Issue was resolved by restarting the service",
    "timestamp": "2025-08-15T10:05:00Z"
  }
}
```

#### GET /alerts/history
Alert history and trends.

**Response:**
```json
{
  "history": [
    {
      "alert_id": "alert_123",
      "name": "High Error Rate",
      "events": [
        {
          "type": "triggered",
          "timestamp": "2025-08-15T09:45:00Z",
          "value": 7.8
        },
        {
          "type": "escalated",
          "timestamp": "2025-08-15T09:50:00Z",
          "reason": "Condition persisted for 5 minutes"
        },
        {
          "type": "resolved",
          "timestamp": "2025-08-15T10:05:00Z",
          "resolved_by": "auto-recovery"
        }
      ]
    }
  ],
  "statistics": {
    "total_alerts": 45,
    "avg_resolution_time": "15m",
    "most_frequent": [
      {
        "alert_name": "High Error Rate",
        "count": 12
      },
      {
        "alert_name": "Resource Exhaustion",
        "count": 8
      }
    ]
  }
}
```

### 6. System Diagnostics API

#### GET /diagnostics/system
Comprehensive system diagnostics.

**Response:**
```json
{
  "timestamp": "2025-08-15T10:00:00Z",
  "system_info": {
    "hostname": "mcp-server-01",
    "os": "Ubuntu 22.04 LTS",
    "architecture": "x86_64",
    "kernel": "5.15.0-52-generic",
    "uptime": "72h30m45s"
  },
  "process_info": {
    "pid": 12345,
    "parent_pid": 1,
    "user": "mcp",
    "command_line": "/usr/bin/mcp-server --config /etc/mcp/config.yaml",
    "working_directory": "/opt/mcp",
    "environment": {
      "MCP_CONFIG": "/etc/mcp/config.yaml",
      "MCP_LOG_LEVEL": "info"
    }
  },
  "resource_usage": {
    "cpu": {
      "usage_percent": 23.4,
      "system_percent": 5.2,
      "user_percent": 18.2,
      "threads": 24
    },
    "memory": {
      "rss": "2.4GB",
      "vms": "3.1GB",
      "percent": 15.2,
      "available": "12.8GB"
    },
    "file_descriptors": {
      "open": 1247,
      "max": 65536,
      "percent": 1.9
    }
  },
  "network": {
    "interfaces": [
      {
        "name": "eth0",
        "ip_address": "10.0.1.100",
        "bytes_sent": 123456789,
        "bytes_recv": 987654321,
        "packets_sent": 654321,
        "packets_recv": 123456
      }
    ],
    "connections": {
      "tcp": {
        "established": 47,
        "listen": 3,
        "time_wait": 12
      }
    }
  }
}
```

#### GET /diagnostics/configuration
Current configuration dump.

**Response:**
```json
{
  "configuration": {
    "server": {
      "host": "0.0.0.0",
      "port": 8080,
      "workers": 8,
      "timeout": 30
    },
    "database": {
      "type": "postgresql",
      "host": "localhost",
      "port": 5432,
      "database": "mcp_server",
      "connection_pool": {
        "min_connections": 5,
        "max_connections": 20
      }
    },
    "logging": {
      "level": "info",
      "format": "json",
      "outputs": ["stdout", "file"],
      "file_path": "/var/log/mcp/server.log"
    },
    "monitoring": {
      "enabled": true,
      "prometheus_endpoint": "/metrics",
      "health_check_interval": "30s"
    },
    "security": {
      "authentication": "jwt",
      "rate_limiting": {
        "enabled": true,
        "requests_per_minute": 1000
      }
    }
  },
  "environment": {
    "NODE_ENV": "production",
    "LOG_LEVEL": "info"
  },
  "feature_flags": {
    "streaming": true,
    "caching": true,
    "experimental_tools": false
  }
}
```

#### POST /diagnostics/trace
Capture execution trace.

**Request:**
```json
{
  "trace_config": {
    "duration": "30s",
    "components": ["tools", "resources", "cache"],
    "level": "detailed",
    "include_stack_traces": true
  }
}
```

**Response:**
```json
{
  "trace_id": "trace_789",
  "status": "capturing",
  "started_at": "2025-08-15T10:00:00Z",
  "estimated_completion": "2025-08-15T10:00:30Z"
}
```

#### GET /diagnostics/trace/{id}
Retrieve captured trace.

**Response:**
```json
{
  "trace_id": "trace_789",
  "status": "completed",
  "started_at": "2025-08-15T10:00:00Z",
  "completed_at": "2025-08-15T10:00:30Z",
  "summary": {
    "total_operations": 1234,
    "unique_operations": 67,
    "slowest_operations": [
      {
        "operation": "analyze_code",
        "duration": "5.67s",
        "frequency": 23
      }
    ]
  },
  "download_url": "/api/v2/monitoring/diagnostics/trace/trace_789/download"
}
```

## WebSocket Real-time Monitoring

### Connection
```javascript
const ws = new WebSocket('ws://server/api/v2/monitoring/realtime');
```

### Subscription Message
```json
{
  "action": "subscribe",
  "channels": [
    "metrics",
    "alerts",
    "logs",
    "performance"
  ],
  "filters": {
    "severity": ["warning", "error", "critical"],
    "components": ["tools", "resources"]
  }
}
```

### Real-time Updates
```json
{
  "channel": "metrics",
  "timestamp": "2025-08-15T10:00:00Z",
  "data": {
    "metric": "mcp_server_requests_total",
    "value": 1235,
    "labels": {
      "method": "tools/call",
      "status": "success"
    }
  }
}
```

```json
{
  "channel": "alerts",
  "timestamp": "2025-08-15T10:00:00Z",
  "data": {
    "alert_id": "alert_124",
    "status": "firing",
    "severity": "critical",
    "message": "High memory usage detected"
  }
}
```

## Security and Authentication

### API Key Authentication
```http
Authorization: Bearer mcp_ak_1234567890abcdef
```

### JWT Authentication
```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Scoped Access
```json
{
  "permissions": {
    "monitoring": {
      "read": true,
      "write": false,
      "admin": false
    },
    "alerts": {
      "read": true,
      "write": true,
      "admin": false
    }
  }
}
```

## Error Handling

### Standard Error Response
```json
{
  "error": {
    "code": "MONITORING_001",
    "message": "Insufficient permissions to access metrics",
    "details": {
      "required_permission": "monitoring.read",
      "current_permissions": ["alerts.read"]
    },
    "timestamp": "2025-08-15T10:00:00Z",
    "request_id": "req_123"
  }
}
```

### Common Error Codes

| Code | Description |
|------|-------------|
| MONITORING_001 | Insufficient permissions |
| MONITORING_002 | Invalid time range |
| MONITORING_003 | Metric not found |
| MONITORING_004 | Alert rule validation failed |
| MONITORING_005 | Rate limit exceeded |

---

This comprehensive monitoring API specification provides complete observability and management capabilities for the Next-Generation MCP Server system, ensuring robust monitoring, alerting, and diagnostic capabilities.