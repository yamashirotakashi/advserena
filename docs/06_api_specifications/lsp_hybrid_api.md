# LSP Hybrid API Specification

## Overview

This document defines the comprehensive API specifications for the LSP Hybrid integration system in the Next-Generation MCP Server, including Serena + python-lsp-specialist bridge APIs, sidecar communication protocols, data synchronization, and performance optimization interfaces.

## API Version

- **Version**: 2.0
- **Base Path**: `/api/v2/lsp-hybrid`
- **Protocol**: HTTP/REST + LSP over stdio/WebSocket
- **Authentication**: Service Token / Internal Communication

## LSP Hybrid Architecture

### Component Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   MCP Client    │    │   MCP Server    │    │  LSP Sidecar    │
│  (Claude Code)  │◄──►│  (NextMCP)      │◄──►│   (Hybrid)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │                        │
                              ▼                        ▼
                    ┌─────────────────┐    ┌─────────────────┐
                    │   Tool Engine   │    │  LSP Coordinator│
                    │   (Enhanced)    │    │   (Serena +     │
                    │                 │    │   python-lsp)   │
                    └─────────────────┘    └─────────────────┘
```

## Core LSP Integration APIs

### 1. LSP Server Management API

#### GET /lsp/servers
List available LSP servers and their status.

**Request:**
```http
GET /api/v2/lsp-hybrid/lsp/servers
Authorization: Bearer <service_token>
```

**Response:**
```json
{
  "lsp_servers": [
    {
      "id": "serena-lsp-001",
      "name": "Serena Semantic Analyzer",
      "type": "serena",
      "status": "running",
      "version": "2.0.0",
      "capabilities": {
        "textDocumentSync": {
          "openClose": true,
          "change": "incremental",
          "save": true
        },
        "completionProvider": {
          "resolveProvider": true,
          "triggerCharacters": [".", "(", "["]
        },
        "hoverProvider": true,
        "definitionProvider": true,
        "referencesProvider": true,
        "documentSymbolProvider": true,
        "workspaceSymbolProvider": true,
        "codeActionProvider": {
          "codeActionKinds": [
            "quickfix",
            "refactor.extract",
            "refactor.rewrite"
          ]
        },
        "diagnosticProvider": {
          "interFileDependencies": true,
          "workspaceDiagnostics": true
        },
        "experimental": {
          "semanticAnalysis": true,
          "crossProjectAnalysis": true,
          "performanceOptimization": true
        }
      },
      "configuration": {
        "workspace_root": "/workspace",
        "analysis_depth": 5,
        "enable_cross_project": true,
        "cache_enabled": true
      },
      "metrics": {
        "uptime": "72h30m",
        "requests_handled": 15678,
        "avg_response_time": "89ms",
        "memory_usage": "245MB",
        "cache_hit_rate": "87.3%"
      }
    },
    {
      "id": "python-lsp-001",
      "name": "Python LSP Specialist",
      "type": "python-lsp",
      "status": "running",
      "version": "1.8.0",
      "capabilities": {
        "textDocumentSync": "full",
        "completionProvider": {
          "resolveProvider": true
        },
        "hoverProvider": true,
        "signatureHelpProvider": {
          "triggerCharacters": ["(", ","]
        },
        "definitionProvider": true,
        "referencesProvider": true,
        "documentHighlightProvider": true,
        "documentSymbolProvider": true,
        "codeActionProvider": true,
        "codeLensProvider": {
          "resolveProvider": false
        },
        "documentFormattingProvider": true,
        "documentRangeFormattingProvider": true,
        "renameProvider": {
          "prepareProvider": true
        },
        "foldingRangeProvider": true,
        "experimental": {
          "typeInlayHints": true,
          "advancedRefactoring": true
        }
      },
      "configuration": {
        "python_path": "/usr/bin/python3",
        "plugins": ["pylsp_mypy", "pylsp_black", "pylsp_isort"],
        "settings": {
          "pylsp.plugins.pycodestyle.enabled": true,
          "pylsp.plugins.mypy.enabled": true,
          "pylsp.plugins.black.enabled": true
        }
      },
      "metrics": {
        "uptime": "72h25m",
        "requests_handled": 23456,
        "avg_response_time": "156ms",
        "memory_usage": "189MB"
      }
    }
  ],
  "coordinator": {
    "status": "healthy",
    "active_bridges": 2,
    "message_queue_size": 5,
    "synchronization_lag": "12ms"
  }
}
```

#### POST /lsp/servers
Create and start a new LSP server instance.

**Request:**
```json
{
  "server": {
    "type": "serena",
    "name": "Serena Project Analyzer",
    "configuration": {
      "workspace_root": "/project/src",
      "analysis_depth": 7,
      "enable_cross_project": true,
      "specialized_modes": ["refactoring", "complexity_analysis"],
      "performance_profile": "high_memory"
    },
    "resources": {
      "memory_limit": "512MB",
      "cpu_limit": "2 cores",
      "timeout": "30s"
    }
  }
}
```

**Response:**
```json
{
  "server": {
    "id": "serena-lsp-002",
    "name": "Serena Project Analyzer",
    "type": "serena",
    "status": "starting",
    "created_at": "2025-08-15T10:00:00Z",
    "estimated_ready_time": "2025-08-15T10:00:30Z",
    "initialization_progress": {
      "current_step": "workspace_analysis",
      "progress": 45,
      "steps": [
        "server_startup",
        "workspace_analysis",
        "symbol_indexing",
        "capability_registration",
        "ready"
      ]
    }
  }
}
```

#### DELETE /lsp/servers/{id}
Stop and remove an LSP server instance.

**Response:**
```json
{
  "status": "stopped",
  "server_id": "serena-lsp-002",
  "stopped_at": "2025-08-15T10:05:00Z",
  "cleanup_actions": [
    "Graceful shutdown initiated",
    "Active connections closed",
    "Cache data persisted",
    "Resources released"
  ],
  "final_metrics": {
    "total_requests": 1234,
    "uptime": "5m",
    "peak_memory": "456MB"
  }
}
```

### 2. Bridge Communication API

#### POST /bridge/messages
Send messages between LSP servers through the bridge.

**Request:**
```json
{
  "message": {
    "source_server": "serena-lsp-001",
    "target_server": "python-lsp-001",
    "message_type": "analysis_request",
    "correlation_id": "corr_123",
    "payload": {
      "method": "textDocument/semanticAnalysis",
      "params": {
        "textDocument": {
          "uri": "file:///project/src/main.py"
        },
        "analysis_type": "complexity",
        "depth": 5,
        "cross_reference": true
      }
    },
    "metadata": {
      "priority": "high",
      "timeout": 30,
      "retry_count": 0
    }
  }
}
```

**Response:**
```json
{
  "message_id": "msg_456",
  "status": "queued",
  "estimated_processing_time": "2s",
  "queue_position": 3,
  "correlation_id": "corr_123",
  "routing": {
    "source_server": "serena-lsp-001",
    "target_server": "python-lsp-001",
    "bridge_node": "bridge_001",
    "routing_time": "5ms"
  }
}
```

#### GET /bridge/messages/{id}
Get message status and response.

**Response:**
```json
{
  "message": {
    "id": "msg_456",
    "correlation_id": "corr_123",
    "status": "completed",
    "created_at": "2025-08-15T10:00:00Z",
    "completed_at": "2025-08-15T10:00:02.156Z",
    "processing_time": "2.156s",
    "response": {
      "result": {
        "analysis": {
          "complexity_score": 7.2,
          "maintainability_index": 78,
          "cognitive_complexity": 12,
          "cyclomatic_complexity": 8,
          "dependencies": [
            {
              "module": "numpy",
              "usage_count": 15,
              "complexity_impact": 2.1
            }
          ],
          "recommendations": [
            {
              "type": "refactor",
              "priority": "medium",
              "description": "Consider breaking down the calculate_metrics function",
              "line_range": [145, 230],
              "estimated_effort": "30m"
            }
          ]
        }
      }
    },
    "metadata": {
      "source_server_response_time": "1.892s",
      "bridge_overhead": "264ms",
      "serialization_time": "12ms"
    }
  }
}
```

#### WebSocket: /bridge/realtime
Real-time message streaming between LSP servers.

**Connection:**
```javascript
const ws = new WebSocket('ws://server/api/v2/lsp-hybrid/bridge/realtime');
```

**Subscribe to Bridge Events:**
```json
{
  "action": "subscribe",
  "channels": [
    "server_communications",
    "analysis_results",
    "diagnostic_updates"
  ],
  "filters": {
    "server_types": ["serena", "python-lsp"],
    "message_types": ["analysis", "diagnostic", "refactoring"]
  }
}
```

**Real-time Message:**
```json
{
  "channel": "analysis_results",
  "timestamp": "2025-08-15T10:00:00Z",
  "event": "cross_analysis_completed",
  "data": {
    "correlation_id": "corr_124",
    "source_server": "serena-lsp-001",
    "target_server": "python-lsp-001",
    "analysis_type": "semantic_refactoring",
    "file_uri": "file:///project/src/models.py",
    "results": {
      "refactoring_suggestions": 5,
      "complexity_improvements": 3,
      "performance_optimizations": 2
    }
  }
}
```

### 3. Data Synchronization API

#### GET /sync/status
Get synchronization status between LSP servers.

**Response:**
```json
{
  "synchronization": {
    "status": "healthy",
    "last_sync": "2025-08-15T10:00:00Z",
    "sync_interval": "30s",
    "pending_operations": 2,
    "servers": [
      {
        "server_id": "serena-lsp-001",
        "sync_status": "up_to_date",
        "last_update": "2025-08-15T09:59:45Z",
        "pending_changes": 0,
        "data_version": "v2.1.45"
      },
      {
        "server_id": "python-lsp-001",
        "sync_status": "syncing",
        "last_update": "2025-08-15T09:59:30Z",
        "pending_changes": 3,
        "data_version": "v2.1.44",
        "sync_progress": 67
      }
    ],
    "conflict_resolution": {
      "active_conflicts": 0,
      "resolution_strategy": "timestamp_based",
      "manual_intervention_required": false
    }
  }
}
```

#### POST /sync/workspace
Synchronize workspace data across LSP servers.

**Request:**
```json
{
  "synchronization": {
    "workspace_uri": "file:///project",
    "servers": ["serena-lsp-001", "python-lsp-001"],
    "sync_type": "full",
    "data_types": [
      "document_symbols",
      "diagnostics",
      "references",
      "semantic_tokens"
    ],
    "options": {
      "force_sync": false,
      "conflict_resolution": "newest_wins",
      "backup_before_sync": true
    }
  }
}
```

**Response:**
```json
{
  "sync_operation": {
    "id": "sync_789",
    "status": "initiated",
    "workspace_uri": "file:///project",
    "started_at": "2025-08-15T10:00:00Z",
    "estimated_completion": "2025-08-15T10:01:30Z",
    "progress": {
      "current_phase": "symbol_synchronization",
      "overall_progress": 25,
      "phases": [
        {
          "name": "document_analysis",
          "status": "completed",
          "progress": 100
        },
        {
          "name": "symbol_synchronization",
          "status": "running",
          "progress": 45
        },
        {
          "name": "diagnostic_sync",
          "status": "pending",
          "progress": 0
        }
      ]
    },
    "statistics": {
      "files_analyzed": 147,
      "symbols_synchronized": 2456,
      "diagnostics_updated": 89,
      "conflicts_resolved": 3
    }
  }
}
```

#### GET /sync/operations/{id}
Get synchronization operation status.

**Response:**
```json
{
  "sync_operation": {
    "id": "sync_789",
    "status": "completed",
    "workspace_uri": "file:///project",
    "started_at": "2025-08-15T10:00:00Z",
    "completed_at": "2025-08-15T10:01:23Z",
    "duration": "1m23s",
    "results": {
      "files_processed": 147,
      "symbols_synchronized": 2456,
      "diagnostics_updated": 89,
      "references_updated": 1234,
      "conflicts_resolved": 3,
      "errors": 0
    },
    "conflict_details": [
      {
        "file": "file:///project/src/utils.py",
        "type": "symbol_definition",
        "resolution": "merged_definitions",
        "details": "Function signature updated from both servers"
      }
    ],
    "performance_metrics": {
      "avg_file_processing_time": "560ms",
      "network_overhead": "89ms",
      "memory_usage_peak": "456MB"
    }
  }
}
```

### 4. Hybrid Analysis API

#### POST /analysis/hybrid
Perform hybrid analysis using multiple LSP servers.

**Request:**
```json
{
  "analysis": {
    "type": "comprehensive_code_review",
    "target": {
      "uri": "file:///project/src/complex_module.py",
      "range": {
        "start": {"line": 100, "character": 0},
        "end": {"line": 200, "character": 0}
      }
    },
    "analysis_config": {
      "serena_analysis": {
        "enabled": true,
        "focus": ["semantic_structure", "refactoring_opportunities", "complexity"],
        "depth": 7,
        "cross_reference": true
      },
      "python_lsp_analysis": {
        "enabled": true,
        "focus": ["syntax_check", "type_analysis", "imports", "formatting"],
        "include_diagnostics": true,
        "include_suggestions": true
      },
      "hybrid_features": {
        "cross_validate_results": true,
        "merge_recommendations": true,
        "prioritize_by_impact": true,
        "generate_unified_report": true
      }
    },
    "output_format": {
      "include_code_snippets": true,
      "include_metrics": true,
      "include_visualizations": false,
      "format": "detailed_json"
    }
  }
}
```

**Response:**
```json
{
  "analysis_id": "analysis_456",
  "status": "processing",
  "started_at": "2025-08-15T10:00:00Z",
  "estimated_completion": "2025-08-15T10:00:15Z",
  "progress": {
    "serena_analysis": {
      "status": "running",
      "progress": 65,
      "current_step": "semantic_analysis"
    },
    "python_lsp_analysis": {
      "status": "completed",
      "progress": 100,
      "results_ready": true
    },
    "hybrid_processing": {
      "status": "pending",
      "progress": 0
    }
  },
  "partial_results": {
    "python_lsp": {
      "diagnostics_count": 3,
      "suggestions_count": 7,
      "type_errors": 1
    }
  }
}
```

#### GET /analysis/{id}/results
Get hybrid analysis results.

**Response:**
```json
{
  "analysis": {
    "id": "analysis_456",
    "status": "completed",
    "started_at": "2025-08-15T10:00:00Z",
    "completed_at": "2025-08-15T10:00:12Z",
    "duration": "12s",
    "target_file": "file:///project/src/complex_module.py",
    "results": {
      "summary": {
        "overall_quality_score": 72,
        "maintainability_index": 68,
        "complexity_score": 8.2,
        "issues_found": 12,
        "recommendations": 8,
        "confidence_level": "high"
      },
      "serena_results": {
        "semantic_analysis": {
          "structure_quality": "good",
          "abstraction_level": "appropriate",
          "coupling_score": 6.5,
          "cohesion_score": 7.8,
          "refactoring_opportunities": [
            {
              "type": "extract_method",
              "location": {"line": 145, "character": 8},
              "description": "Extract complex calculation into separate method",
              "impact": "medium",
              "effort": "15m"
            },
            {
              "type": "reduce_complexity",
              "location": {"line": 167, "character": 4},
              "description": "Simplify conditional logic using early returns",
              "impact": "high",
              "effort": "10m"
            }
          ],
          "complexity_analysis": {
            "cyclomatic_complexity": 8,
            "cognitive_complexity": 12,
            "nesting_depth": 4,
            "hotspots": [
              {"line": 145, "complexity": 6},
              {"line": 167, "complexity": 4}
            ]
          }
        }
      },
      "python_lsp_results": {
        "diagnostics": [
          {
            "severity": "error",
            "message": "Undefined variable 'result'",
            "range": {
              "start": {"line": 152, "character": 12},
              "end": {"line": 152, "character": 18}
            },
            "code": "undefined-variable"
          },
          {
            "severity": "warning",
            "message": "Unused import 'sys'",
            "range": {
              "start": {"line": 3, "character": 7},
              "end": {"line": 3, "character": 10}
            },
            "code": "unused-import"
          }
        ],
        "type_analysis": {
          "type_coverage": 78,
          "type_errors": 1,
          "missing_annotations": 5,
          "suggestions": [
            {
              "type": "add_type_annotation",
              "location": {"line": 120, "character": 4},
              "suggestion": "def process_data(self, data: List[Dict[str, Any]]) -> Dict[str, int]:"
            }
          ]
        },
        "formatting_issues": [
          {
            "type": "line_too_long",
            "line": 178,
            "length": 95,
            "max_length": 88
          }
        ]
      },
      "hybrid_insights": {
        "cross_validated_issues": [
          {
            "issue_type": "complexity_with_type_errors",
            "description": "High complexity method also has type safety issues",
            "location": {"line": 145, "character": 8},
            "serena_finding": "extract_method",
            "python_lsp_finding": "missing_type_annotation",
            "combined_recommendation": "Extract method and add proper type annotations",
            "priority": "high",
            "estimated_effort": "25m"
          }
        ],
        "unified_recommendations": [
          {
            "priority": 1,
            "type": "refactor_and_type",
            "description": "Refactor complex_calculation method and add type annotations",
            "impact": "high",
            "effort": "25m",
            "files_affected": 1
          },
          {
            "priority": 2,
            "type": "fix_undefined_variable",
            "description": "Fix undefined variable 'result'",
            "impact": "critical",
            "effort": "5m",
            "files_affected": 1
          }
        ],
        "quality_trends": {
          "improvement_potential": 25,
          "risk_areas": ["error_handling", "type_safety", "complexity"],
          "strengths": ["documentation", "naming_conventions"]
        }
      }
    },
    "metadata": {
      "serena_processing_time": "8.2s",
      "python_lsp_processing_time": "3.4s",
      "hybrid_merge_time": "0.6s",
      "total_overhead": "0.8s",
      "cache_usage": {
        "serena_cache_hits": 12,
        "python_lsp_cache_hits": 8,
        "cache_efficiency": "78%"
      }
    }
  }
}
```

### 5. Performance Optimization API

#### GET /performance/metrics
Get LSP hybrid system performance metrics.

**Response:**
```json
{
  "performance_metrics": {
    "timestamp": "2025-08-15T10:00:00Z",
    "system_overview": {
      "total_servers": 2,
      "active_connections": 47,
      "message_throughput": 145.7,
      "avg_response_time": "156ms",
      "error_rate": 0.8
    },
    "server_metrics": [
      {
        "server_id": "serena-lsp-001",
        "type": "serena",
        "performance": {
          "requests_per_second": 23.4,
          "avg_response_time": "234ms",
          "p95_response_time": "456ms",
          "p99_response_time": "789ms",
          "memory_usage": "245MB",
          "cpu_usage": 15.6,
          "cache_hit_rate": 87.3,
          "error_rate": 0.5
        },
        "capacity": {
          "max_concurrent_requests": 50,
          "current_load": 67,
          "queue_depth": 3,
          "available_capacity": 33
        }
      },
      {
        "server_id": "python-lsp-001",
        "type": "python-lsp",
        "performance": {
          "requests_per_second": 45.8,
          "avg_response_time": "123ms",
          "p95_response_time": "234ms",
          "p99_response_time": "456ms",
          "memory_usage": "189MB",
          "cpu_usage": 12.3,
          "cache_hit_rate": 92.1,
          "error_rate": 1.2
        },
        "capacity": {
          "max_concurrent_requests": 100,
          "current_load": 43,
          "queue_depth": 1,
          "available_capacity": 57
        }
      }
    ],
    "bridge_performance": {
      "message_routing_time": "5ms",
      "serialization_overhead": "12ms",
      "network_latency": "8ms",
      "queue_processing_time": "23ms",
      "total_bridge_overhead": "48ms"
    },
    "synchronization_metrics": {
      "sync_frequency": "every_30s",
      "avg_sync_duration": "1.2s",
      "data_consistency_score": 98.7,
      "conflicts_per_hour": 0.3,
      "sync_success_rate": 99.8
    }
  }
}
```

#### POST /performance/optimize
Trigger performance optimization.

**Request:**
```json
{
  "optimization": {
    "target": "hybrid_system",
    "strategies": [
      "cache_optimization",
      "load_balancing",
      "memory_cleanup",
      "connection_pooling"
    ],
    "parameters": {
      "cache_cleanup_threshold": 80,
      "memory_pressure_threshold": 75,
      "connection_rebalance": true,
      "aggressive_optimization": false
    }
  }
}
```

**Response:**
```json
{
  "optimization": {
    "id": "opt_123",
    "status": "running",
    "started_at": "2025-08-15T10:00:00Z",
    "estimated_completion": "2025-08-15T10:00:45Z",
    "strategies_applied": [
      {
        "name": "cache_optimization",
        "status": "completed",
        "results": {
          "cache_entries_cleaned": 1234,
          "memory_freed": "89MB",
          "hit_rate_improvement": "4.2%"
        }
      },
      {
        "name": "load_balancing",
        "status": "running",
        "progress": 65,
        "current_action": "Rebalancing connections across servers"
      }
    ],
    "performance_impact": {
      "response_time_improvement": "12%",
      "memory_usage_reduction": "8%",
      "throughput_increase": "6%"
    }
  }
}
```

### 6. Diagnostic and Troubleshooting API

#### GET /diagnostics/hybrid
Comprehensive hybrid system diagnostics.

**Response:**
```json
{
  "diagnostics": {
    "timestamp": "2025-08-15T10:00:00Z",
    "overall_status": "healthy",
    "system_health": {
      "coordinator_status": "healthy",
      "bridge_status": "healthy",
      "sync_status": "healthy",
      "performance_status": "optimal"
    },
    "server_diagnostics": [
      {
        "server_id": "serena-lsp-001",
        "status": "healthy",
        "uptime": "72h30m",
        "health_checks": {
          "initialization": "passed",
          "workspace_analysis": "passed",
          "symbol_indexing": "passed",
          "memory_usage": "normal",
          "response_time": "normal"
        },
        "issues": [],
        "recommendations": [
          "Consider increasing cache size for better performance"
        ]
      },
      {
        "server_id": "python-lsp-001",
        "status": "warning",
        "uptime": "72h25m",
        "health_checks": {
          "initialization": "passed",
          "plugin_loading": "passed",
          "syntax_checking": "passed",
          "memory_usage": "elevated",
          "response_time": "slow"
        },
        "issues": [
          {
            "severity": "warning",
            "type": "performance_degradation",
            "description": "Response times elevated above threshold",
            "current_value": "245ms",
            "threshold": "200ms",
            "recommendations": [
              "Check for memory pressure",
              "Review plugin configuration",
              "Consider server restart"
            ]
          }
        ]
      }
    ],
    "communication_diagnostics": {
      "bridge_latency": "12ms",
      "message_queue_size": 3,
      "failed_messages_last_hour": 2,
      "retry_rate": "0.5%",
      "communication_patterns": [
        {
          "source": "serena-lsp-001",
          "target": "python-lsp-001",
          "message_count": 234,
          "avg_response_time": "156ms",
          "error_rate": "0.8%"
        }
      ]
    },
    "synchronization_diagnostics": {
      "last_full_sync": "2025-08-15T09:30:00Z",
      "sync_lag": "15ms",
      "pending_sync_operations": 1,
      "data_consistency_issues": [],
      "conflict_resolution_stats": {
        "conflicts_detected": 3,
        "auto_resolved": 3,
        "manual_intervention_needed": 0
      }
    }
  }
}
```

#### POST /diagnostics/trace
Capture detailed execution trace for troubleshooting.

**Request:**
```json
{
  "trace_config": {
    "duration": "60s",
    "components": [
      "bridge_communication",
      "server_interactions",
      "synchronization",
      "performance_metrics"
    ],
    "detail_level": "verbose",
    "include_payloads": false,
    "filters": {
      "message_types": ["analysis", "diagnostic"],
      "severity_levels": ["warning", "error"]
    }
  }
}
```

**Response:**
```json
{
  "trace": {
    "id": "trace_456",
    "status": "capturing",
    "started_at": "2025-08-15T10:00:00Z",
    "estimated_completion": "2025-08-15T10:01:00Z",
    "components_traced": [
      "bridge_communication",
      "server_interactions",
      "synchronization",
      "performance_metrics"
    ],
    "progress": {
      "captured_events": 1234,
      "filtered_events": 234,
      "storage_used": "45MB"
    }
  }
}
```

## Security and Access Control

### Service Authentication
```json
{
  "service_auth": {
    "type": "mutual_tls",
    "client_cert": "/etc/ssl/certs/lsp-client.crt",
    "client_key": "/etc/ssl/private/lsp-client.key",
    "ca_cert": "/etc/ssl/certs/ca.crt",
    "verify_hostname": true
  }
}
```

### API Scopes
```json
{
  "api_key": "lsp_hybrid_1234567890abcdef",
  "scopes": [
    "lsp:servers:read",
    "lsp:servers:write",
    "lsp:bridge:communicate",
    "lsp:sync:trigger",
    "lsp:analysis:run",
    "lsp:diagnostics:read"
  ]
}
```

## Error Handling

### Standard Error Response
```json
{
  "error": {
    "code": "LSP_HYBRID_001",
    "message": "LSP server not responding",
    "details": {
      "server_id": "serena-lsp-001",
      "last_response": "2025-08-15T09:55:00Z",
      "timeout_duration": "30s",
      "retry_attempts": 3
    },
    "recovery_suggestions": [
      "Check server health status",
      "Restart LSP server",
      "Verify network connectivity",
      "Review server logs"
    ],
    "timestamp": "2025-08-15T10:00:00Z",
    "request_id": "req_789"
  }
}
```

### Common Error Codes

| Code | Description |
|------|-------------|
| LSP_HYBRID_001 | LSP server not responding |
| LSP_HYBRID_002 | Bridge communication failure |
| LSP_HYBRID_003 | Synchronization conflict |
| LSP_HYBRID_004 | Analysis timeout |
| LSP_HYBRID_005 | Invalid server configuration |
| LSP_HYBRID_006 | Performance threshold exceeded |

---

This comprehensive LSP Hybrid API specification provides complete integration capabilities for combining Serena semantic analysis with python-lsp-specialist functionality, enabling powerful hybrid code analysis and development assistance within the Next-Generation MCP Server ecosystem.