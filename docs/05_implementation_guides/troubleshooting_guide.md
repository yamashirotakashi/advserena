# Troubleshooting Implementation Guide

## Overview
This guide provides comprehensive troubleshooting procedures for common issues, diagnostic tools, performance problems, and emergency procedures for NEXTMCP.

## Table of Contents
1. [Common Issues](#common-issues)
2. [Diagnostic Procedures](#diagnostic-procedures)
3. [Performance Troubleshooting](#performance-troubleshooting)
4. [Emergency Procedures](#emergency-procedures)
5. [Support Escalation](#support-escalation)
6. [Tools and Utilities](#tools-and-utilities)

## Common Issues

### MCP Server Connection Issues

#### Problem: MCP Server Connection Timeout
```bash
# Symptoms
Error: Connection timeout to MCP server 'filesystem'
Server status: DISCONNECTED
No response after 30 seconds
```

**Diagnosis Steps:**
```bash
# 1. Check server status
kubectl get pods -l app=nextmcp
kubectl logs -l app=nextmcp --tail=100 | grep "mcp.*error"

# 2. Test network connectivity
kubectl exec deployment/nextmcp-app -- nc -zv mcp-server 3000

# 3. Check MCP server health
curl http://mcp-server:3000/health

# 4. Verify configuration
kubectl get configmap nextmcp-config -o yaml | grep -A 10 "mcp_servers"
```

**Solutions:**
```typescript
// 1. Increase timeout in configuration
export const MCP_CONFIG = {
  connectionTimeout: 60000, // Increase from 30s to 60s
  retryAttempts: 5,
  retryDelay: 2000
};

// 2. Implement connection pooling
export class MCPConnectionPool {
  private pools: Map<string, MCPConnection[]> = new Map();
  
  async getConnection(serverId: string): Promise<MCPConnection> {
    const pool = this.pools.get(serverId) || [];
    const available = pool.find(conn => !conn.busy);
    
    if (available) {
      return available;
    }
    
    return this.createConnection(serverId);
  }
}

// 3. Add circuit breaker pattern
export class MCPCircuitBreaker {
  private failures = 0;
  private lastFailTime = 0;
  private state: 'CLOSED' | 'OPEN' | 'HALF_OPEN' = 'CLOSED';
  
  async call<T>(operation: () => Promise<T>): Promise<T> {
    if (this.state === 'OPEN') {
      if (Date.now() - this.lastFailTime < 60000) {
        throw new Error('Circuit breaker is OPEN');
      }
      this.state = 'HALF_OPEN';
    }
    
    try {
      const result = await operation();
      this.onSuccess();
      return result;
    } catch (error) {
      this.onFailure();
      throw error;
    }
  }
}
```

#### Problem: Invalid MCP Protocol Messages
```bash
# Symptoms
Error: Invalid JSON-RPC message format
Error: Method 'unknown_method' not supported
Response ID mismatch
```

**Diagnosis:**
```bash
# 1. Enable protocol debugging
export MCP_DEBUG=true
kubectl set env deployment/nextmcp-app MCP_DEBUG=true

# 2. Check message formats in logs
kubectl logs deployment/nextmcp-app | grep "mcp_protocol" | jq '.'

# 3. Validate against JSON-RPC schema
node scripts/validate-mcp-messages.js
```

**Solutions:**
```typescript
// 1. Add message validation
import Ajv from 'ajv';

export class MCPMessageValidator {
  private ajv = new Ajv();
  private requestSchema = {
    type: 'object',
    properties: {
      jsonrpc: { type: 'string', enum: ['2.0'] },
      method: { type: 'string' },
      params: { type: 'object' },
      id: { type: ['string', 'number'] }
    },
    required: ['jsonrpc', 'method']
  };
  
  validateRequest(message: any): boolean {
    return this.ajv.validate(this.requestSchema, message);
  }
}

// 2. Implement message sanitization
export class MCPMessageSanitizer {
  sanitizeRequest(request: any): MCPRequest {
    return {
      jsonrpc: '2.0',
      method: String(request.method || '').trim(),
      params: this.sanitizeParams(request.params),
      id: request.id || this.generateId()
    };
  }
  
  private sanitizeParams(params: any): any {
    if (typeof params !== 'object' || params === null) {
      return {};
    }
    
    // Remove potentially dangerous properties
    const sanitized = { ...params };
    delete sanitized.__proto__;
    delete sanitized.constructor;
    
    return sanitized;
  }
}
```

### Application Performance Issues

#### Problem: High Memory Usage
```bash
# Symptoms
Memory usage: 85% of limit
OOM kills detected
Slow response times
GC pressure high
```

**Diagnosis:**
```bash
# 1. Check memory usage
kubectl top pods -l app=nextmcp
kubectl describe pod <pod-name> | grep -A 5 "Limits\|Requests"

# 2. Get memory dump
kubectl exec <pod-name> -- node --expose-gc --max-old-space-size=4096 scripts/heap-dump.js

# 3. Analyze with heap profiler
node --inspect scripts/memory-analyzer.js heap-dump.heapsnapshot
```

**Solutions:**
```typescript
// 1. Implement memory monitoring
export class MemoryMonitor {
  private interval: NodeJS.Timeout;
  
  startMonitoring(): void {
    this.interval = setInterval(() => {
      const usage = process.memoryUsage();
      const usedMB = usage.heapUsed / 1024 / 1024;
      const totalMB = usage.heapTotal / 1024 / 1024;
      
      if (usedMB > 1024) { // 1GB threshold
        this.logger.warn(`High memory usage: ${usedMB.toFixed(2)}MB`);
        
        // Force garbage collection if available
        if (global.gc) {
          global.gc();
        }
      }
      
      // Record metrics
      this.metrics.memoryUsage.set(usedMB);
    }, 30000);
  }
}

// 2. Add connection cleanup
export class MCPConnectionManager {
  private connections: Map<string, MCPConnection> = new Map();
  private cleanupInterval: NodeJS.Timeout;
  
  startCleanup(): void {
    this.cleanupInterval = setInterval(() => {
      const now = Date.now();
      
      for (const [id, connection] of this.connections) {
        if (now - connection.lastUsed > 300000) { // 5 minutes
          connection.close();
          this.connections.delete(id);
        }
      }
    }, 60000);
  }
}

// 3. Implement request caching with TTL
export class ResponseCache {
  private cache = new Map<string, { data: any; expires: number }>();
  
  get(key: string): any | null {
    const entry = this.cache.get(key);
    if (!entry || Date.now() > entry.expires) {
      this.cache.delete(key);
      return null;
    }
    return entry.data;
  }
  
  set(key: string, data: any, ttlMs = 300000): void {
    this.cache.set(key, {
      data,
      expires: Date.now() + ttlMs
    });
    
    // Prevent cache from growing too large
    if (this.cache.size > 1000) {
      this.cleanup();
    }
  }
}
```

#### Problem: Database Connection Pool Exhaustion
```bash
# Symptoms
Error: Connection pool exhausted
Database timeout errors
Slow query responses
Active connections: 100/100
```

**Solutions:**
```typescript
// 1. Implement connection pool monitoring
export class DatabasePoolMonitor {
  constructor(private pool: any) {}
  
  getStats(): PoolStats {
    return {
      total: this.pool.totalCount,
      active: this.pool.totalCount - this.pool.idleCount,
      idle: this.pool.idleCount,
      waiting: this.pool.waitingCount
    };
  }
  
  startMonitoring(): void {
    setInterval(() => {
      const stats = this.getStats();
      
      if (stats.active / stats.total > 0.8) {
        this.logger.warn('Database pool usage high', stats);
      }
      
      // Record metrics
      this.metrics.dbPoolActive.set(stats.active);
      this.metrics.dbPoolWaiting.set(stats.waiting);
    }, 30000);
  }
}

// 2. Add connection retry logic
export class DatabaseService {
  async executeQuery<T>(query: string, params: any[] = []): Promise<T> {
    const maxRetries = 3;
    let attempt = 0;
    
    while (attempt < maxRetries) {
      try {
        return await this.pool.query(query, params);
      } catch (error) {
        attempt++;
        
        if (this.isRetryableError(error) && attempt < maxRetries) {
          await this.delay(1000 * attempt); // Exponential backoff
          continue;
        }
        
        throw error;
      }
    }
  }
  
  private isRetryableError(error: any): boolean {
    return error.code === 'ECONNRESET' || 
           error.code === 'ECONNREFUSED' ||
           error.message.includes('connection pool');
  }
}
```

## Diagnostic Procedures

### Health Check Diagnostics
```bash
#!/bin/bash
# scripts/health-diagnostics.sh

echo "=== NEXTMCP Health Diagnostics ==="

# 1. Application health
echo "1. Checking application health..."
APP_HEALTH=$(curl -s -o /dev/null -w "%{http_code}" http://nextmcp-service:3000/health)
if [ "$APP_HEALTH" != "200" ]; then
  echo "❌ Application health check failed (HTTP $APP_HEALTH)"
else
  echo "✅ Application health check passed"
fi

# 2. Database connectivity
echo "2. Checking database connectivity..."
kubectl exec deployment/nextmcp-app -- npm run db:health-check

# 3. MCP server connectivity
echo "3. Checking MCP server connectivity..."
kubectl exec deployment/nextmcp-app -- npm run mcp:health-check

# 4. Resource usage
echo "4. Checking resource usage..."
kubectl top pods -l app=nextmcp

# 5. Error rate analysis
echo "5. Analyzing error rates..."
ERROR_RATE=$(kubectl exec deployment/prometheus -- \
  promtool query instant 'sum(rate(http_requests_total{job="nextmcp-app",status=~"5.."}[5m])) / sum(rate(http_requests_total{job="nextmcp-app"}[5m]))' \
  | tail -1 | awk '{print $2}')

if (( $(echo "$ERROR_RATE > 0.05" | bc -l) )); then
  echo "❌ High error rate detected: $ERROR_RATE"
else
  echo "✅ Error rate normal: $ERROR_RATE"
fi

# 6. Recent errors
echo "6. Recent errors from logs..."
kubectl logs deployment/nextmcp-app --since=10m | grep -i error | tail -10
```

### Network Diagnostics
```bash
#!/bin/bash
# scripts/network-diagnostics.sh

POD_NAME=$(kubectl get pods -l app=nextmcp -o jsonpath='{.items[0].metadata.name}')

echo "=== Network Diagnostics for $POD_NAME ==="

# 1. Pod networking
echo "1. Pod IP and network interface..."
kubectl exec $POD_NAME -- ip addr show

# 2. DNS resolution
echo "2. DNS resolution test..."
kubectl exec $POD_NAME -- nslookup kubernetes.default.svc.cluster.local
kubectl exec $POD_NAME -- nslookup prometheus.monitoring.svc.cluster.local

# 3. Service connectivity
echo "3. Testing service connectivity..."
kubectl exec $POD_NAME -- nc -zv postgres-service 5432
kubectl exec $POD_NAME -- nc -zv redis-service 6379
kubectl exec $POD_NAME -- nc -zv prometheus 9090

# 4. External connectivity
echo "4. Testing external connectivity..."
kubectl exec $POD_NAME -- curl -I https://httpbin.org/status/200

# 5. Network policies
echo "5. Network policies affecting pod..."
kubectl get networkpolicies -o yaml | grep -A 20 -B 5 nextmcp
```

### Log Analysis Scripts
```bash
#!/bin/bash
# scripts/log-analysis.sh

TIME_RANGE=${1:-"1h"}
NAMESPACE=${2:-"default"}

echo "=== Log Analysis (last $TIME_RANGE) ==="

# 1. Error analysis
echo "1. Error frequency analysis..."
kubectl logs -l app=nextmcp --since=$TIME_RANGE -n $NAMESPACE | \
  grep -i error | \
  awk '{print $1, $2, $3}' | \
  sort | uniq -c | sort -nr | head -10

# 2. Performance analysis
echo "2. Slow request analysis..."
kubectl logs -l app=nextmcp --since=$TIME_RANGE -n $NAMESPACE | \
  grep "response_time" | \
  awk -F'response_time:' '{print $2}' | \
  awk '{if ($1 > 1000) print}' | \
  sort -nr | head -10

# 3. MCP protocol errors
echo "3. MCP protocol error analysis..."
kubectl logs -l app=nextmcp --since=$TIME_RANGE -n $NAMESPACE | \
  grep "mcp_error" | \
  jq -r '.error_type' | \
  sort | uniq -c | sort -nr

# 4. Memory usage patterns
echo "4. Memory usage patterns..."
kubectl logs -l app=nextmcp --since=$TIME_RANGE -n $NAMESPACE | \
  grep "memory_usage" | \
  jq -r '.memory_mb' | \
  awk '{sum+=$1; count++} END {print "Average:", sum/count "MB"}'
```

## Performance Troubleshooting

### Response Time Analysis
```typescript
// diagnostics/performance-analyzer.ts
export class PerformanceAnalyzer {
  async analyzeSlowRequests(timeRangeMs = 3600000): Promise<SlowRequestAnalysis> {
    const slowRequests = await this.getSlowRequests(timeRangeMs);
    
    const analysis = {
      totalSlowRequests: slowRequests.length,
      averageResponseTime: this.calculateAverage(slowRequests.map(r => r.responseTime)),
      topSlowEndpoints: this.groupBy(slowRequests, 'endpoint')
        .sort((a, b) => b.count - a.count)
        .slice(0, 10),
      timeDistribution: this.analyzeTimeDistribution(slowRequests),
      recommendations: this.generateRecommendations(slowRequests)
    };
    
    return analysis;
  }
  
  private generateRecommendations(slowRequests: SlowRequest[]): string[] {
    const recommendations = [];
    
    // Database query analysis
    const dbRequests = slowRequests.filter(r => r.hasDbQueries);
    if (dbRequests.length > slowRequests.length * 0.6) {
      recommendations.push('Consider database query optimization or indexing');
    }
    
    // MCP server analysis
    const mcpRequests = slowRequests.filter(r => r.hasMCPCalls);
    if (mcpRequests.length > slowRequests.length * 0.4) {
      recommendations.push('Review MCP server performance and connection pooling');
    }
    
    // Memory pressure analysis
    const highMemoryRequests = slowRequests.filter(r => r.memoryUsageMB > 500);
    if (highMemoryRequests.length > 0) {
      recommendations.push('Investigate memory usage and implement caching');
    }
    
    return recommendations;
  }
}
```

### Database Performance Diagnostics
```sql
-- Database performance queries

-- 1. Slow query analysis
SELECT 
  query,
  mean_exec_time,
  calls,
  total_exec_time,
  (total_exec_time / sum(total_exec_time) over()) * 100 as percentage
FROM pg_stat_statements 
WHERE mean_exec_time > 100 
ORDER BY mean_exec_time DESC 
LIMIT 10;

-- 2. Index usage analysis
SELECT 
  schemaname,
  tablename,
  idx_scan,
  seq_scan,
  idx_scan / NULLIF(seq_scan + idx_scan, 0) * 100 AS index_usage_percentage
FROM pg_stat_user_tables 
WHERE seq_scan + idx_scan > 0
ORDER BY index_usage_percentage;

-- 3. Lock analysis
SELECT 
  blocked_locks.pid AS blocked_pid,
  blocked_activity.usename AS blocked_user,
  blocking_locks.pid AS blocking_pid,
  blocking_activity.usename AS blocking_user,
  blocked_activity.query AS blocked_statement,
  blocking_activity.query AS blocking_statement
FROM pg_catalog.pg_locks blocked_locks
JOIN pg_catalog.pg_stat_activity blocked_activity 
  ON blocked_activity.pid = blocked_locks.pid
JOIN pg_catalog.pg_locks blocking_locks 
  ON blocking_locks.locktype = blocked_locks.locktype
WHERE NOT blocked_locks.granted;
```

### Load Testing Scripts
```bash
#!/bin/bash
# scripts/load-test.sh

ENDPOINT=${1:-"http://nextmcp-service:3000"}
DURATION=${2:-"5m"}
VUS=${3:-"50"}

echo "Starting load test against $ENDPOINT"
echo "Duration: $DURATION, Virtual Users: $VUS"

# Create k6 test script
cat > load-test.js << EOF
import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  vus: $VUS,
  duration: '$DURATION',
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.1'],
  },
};

export default function() {
  // Test main endpoints
  let response = http.get('$ENDPOINT/health');
  check(response, {
    'status is 200': (r) => r.status === 200,
  });
  
  response = http.get('$ENDPOINT/api/mcp/servers');
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
  
  // Test MCP communication
  let payload = JSON.stringify({
    jsonrpc: '2.0',
    method: 'server/list',
    id: 1
  });
  
  response = http.post('$ENDPOINT/api/mcp/request', payload, {
    headers: { 'Content-Type': 'application/json' },
  });
  
  check(response, {
    'MCP request successful': (r) => r.status === 200,
  });
  
  sleep(1);
}
EOF

# Run load test
k6 run load-test.js

# Clean up
rm load-test.js
```

## Emergency Procedures

### Critical System Failure Response
```bash
#!/bin/bash
# scripts/emergency-response.sh

INCIDENT_ID=${1:-$(date +%Y%m%d-%H%M%S)}
SEVERITY=${2:-"critical"}

echo "=== EMERGENCY RESPONSE ACTIVATED ==="
echo "Incident ID: $INCIDENT_ID"
echo "Severity: $SEVERITY"
echo "Timestamp: $(date)"

# 1. Immediate assessment
echo "1. Performing immediate system assessment..."

# Check if any pods are running
RUNNING_PODS=$(kubectl get pods -l app=nextmcp --field-selector=status.phase=Running --no-headers | wc -l)
echo "Running pods: $RUNNING_PODS"

if [ "$RUNNING_PODS" -eq 0 ]; then
  echo "❌ CRITICAL: No running pods detected"
  
  # Emergency pod restart
  kubectl delete pods -l app=nextmcp
  kubectl rollout restart deployment/nextmcp-app
  
  echo "Emergency restart initiated..."
fi

# 2. Scale up if needed
echo "2. Checking if scale-up is needed..."
DESIRED_REPLICAS=$(kubectl get deployment nextmcp-app -o jsonpath='{.spec.replicas}')
READY_REPLICAS=$(kubectl get deployment nextmcp-app -o jsonpath='{.status.readyReplicas}')

if [ "$READY_REPLICAS" -lt "$DESIRED_REPLICAS" ]; then
  echo "Scaling up to emergency capacity..."
  kubectl scale deployment nextmcp-app --replicas=10
fi

# 3. Enable emergency mode
echo "3. Activating emergency mode..."
kubectl patch configmap nextmcp-config --patch '{
  "data": {
    "EMERGENCY_MODE": "true",
    "RATE_LIMIT_DISABLED": "true",
    "DEBUG_LOGGING": "true"
  }
}'

# 4. Redirect traffic to backup if available
if kubectl get service nextmcp-backup &>/dev/null; then
  echo "4. Redirecting to backup service..."
  kubectl patch service nextmcp-service --patch '{
    "spec": {
      "selector": {
        "app": "nextmcp-backup"
      }
    }
  }'
fi

# 5. Collect diagnostic data
echo "5. Collecting diagnostic data..."
mkdir -p emergency-diagnostics/$INCIDENT_ID
kubectl describe pods -l app=nextmcp > emergency-diagnostics/$INCIDENT_ID/pod-describe.txt
kubectl logs -l app=nextmcp --all-containers > emergency-diagnostics/$INCIDENT_ID/all-logs.txt
kubectl get events --sort-by=.metadata.creationTimestamp > emergency-diagnostics/$INCIDENT_ID/events.txt

# 6. Notify stakeholders
echo "6. Notifying stakeholders..."
bash scripts/notify-emergency.sh --incident=$INCIDENT_ID --severity=$SEVERITY

echo "Emergency response completed. Monitor system recovery."
```

### Database Emergency Recovery
```bash
#!/bin/bash
# scripts/db-emergency-recovery.sh

echo "=== DATABASE EMERGENCY RECOVERY ==="

# 1. Check database status
echo "1. Checking database status..."
DB_STATUS=$(kubectl exec deployment/postgres -- pg_isready -U nextmcp)

if [[ $DB_STATUS != *"accepting connections"* ]]; then
  echo "❌ Database not accepting connections"
  
  # Restart database
  kubectl rollout restart deployment/postgres
  kubectl wait --for=condition=ready pod -l app=postgres --timeout=300s
fi

# 2. Check for corruption
echo "2. Checking for database corruption..."
kubectl exec deployment/postgres -- psql -U nextmcp -d nextmcp -c "
  SELECT datname, pg_database_size(datname) as size 
  FROM pg_database 
  WHERE datname = 'nextmcp';"

# 3. Restore from backup if needed
if [ "$1" == "restore" ]; then
  echo "3. Restoring from latest backup..."
  
  # Find latest backup
  LATEST_BACKUP=$(ls -t /backups/db/*.sql | head -1)
  echo "Restoring from: $LATEST_BACKUP"
  
  # Stop application
  kubectl scale deployment nextmcp-app --replicas=0
  
  # Restore database
  kubectl exec deployment/postgres -- psql -U postgres -c "DROP DATABASE IF EXISTS nextmcp;"
  kubectl exec deployment/postgres -- psql -U postgres -c "CREATE DATABASE nextmcp OWNER nextmcp;"
  kubectl exec -i deployment/postgres -- psql -U nextmcp -d nextmcp < $LATEST_BACKUP
  
  # Restart application
  kubectl scale deployment nextmcp-app --replicas=3
fi

echo "Database recovery procedures completed"
```

## Support Escalation

### Escalation Matrix
```yaml
# support/escalation-matrix.yaml
escalation_levels:
  L1_Support:
    - name: "First Line Support"
    - response_time: "15 minutes"
    - contact: "support@nextmcp.com"
    - handles:
      - User access issues
      - Basic functionality problems
      - Configuration questions
      
  L2_Engineering:
    - name: "Engineering Team"
    - response_time: "2 hours"
    - contact: "engineering@nextmcp.com"
    - handles:
      - Performance issues
      - Integration problems
      - MCP protocol issues
      - Database connectivity
      
  L3_Architecture:
    - name: "Senior Engineering/Architecture"
    - response_time: "4 hours"
    - contact: "architects@nextmcp.com"
    - handles:
      - System design issues
      - Scalability problems
      - Security incidents
      - Data corruption
      
  Emergency:
    - name: "Emergency Response Team"
    - response_time: "30 minutes"
    - contact: "emergency@nextmcp.com"
    - handles:
      - System down scenarios
      - Data loss incidents
      - Security breaches
      - Compliance violations

severity_definitions:
  Critical:
    description: "System down, data loss, security breach"
    escalation_time: "30 minutes"
    auto_escalate_to: "Emergency"
    
  High:
    description: "Major functionality impacted, performance degraded"
    escalation_time: "2 hours"
    auto_escalate_to: "L3_Architecture"
    
  Medium:
    description: "Minor functionality issues, workaround available"
    escalation_time: "8 hours"
    auto_escalate_to: "L2_Engineering"
    
  Low:
    description: "Enhancement requests, documentation issues"
    escalation_time: "24 hours"
    auto_escalate_to: "L2_Engineering"
```

### Incident Response Playbook
```typescript
// support/incident-response.ts
export interface IncidentResponse {
  id: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  title: string;
  description: string;
  steps: ResponseStep[];
  contacts: string[];
  escalationTime: number;
}

export const INCIDENT_PLAYBOOKS: Record<string, IncidentResponse> = {
  'mcp-server-down': {
    id: 'mcp-server-down',
    severity: 'high',
    title: 'MCP Server Connection Failure',
    description: 'One or more MCP servers are unreachable',
    steps: [
      {
        step: 1,
        action: 'Verify network connectivity',
        command: 'kubectl exec deployment/nextmcp-app -- nc -zv <server> <port>',
        expectedResult: 'Connection successful'
      },
      {
        step: 2,
        action: 'Check server health endpoint',
        command: 'curl http://<server>/health',
        expectedResult: 'HTTP 200 response'
      },
      {
        step: 3,
        action: 'Review server logs',
        command: 'kubectl logs deployment/<server-name>',
        expectedResult: 'Identify error patterns'
      },
      {
        step: 4,
        action: 'Restart server if needed',
        command: 'kubectl rollout restart deployment/<server-name>',
        expectedResult: 'Server returns to healthy state'
      }
    ],
    contacts: ['engineering@nextmcp.com'],
    escalationTime: 3600000 // 1 hour
  },
  
  'high-error-rate': {
    id: 'high-error-rate',
    severity: 'critical',
    title: 'High Error Rate Detected',
    description: 'Error rate above 5% for sustained period',
    steps: [
      {
        step: 1,
        action: 'Check current error rate',
        command: 'kubectl exec deployment/prometheus -- promtool query instant \'nextmcp:error_rate\'',
        expectedResult: 'Current error rate percentage'
      },
      {
        step: 2,
        action: 'Identify error sources',
        command: 'kubectl logs -l app=nextmcp --since=10m | grep ERROR | head -20',
        expectedResult: 'Recent error messages'
      },
      {
        step: 3,
        action: 'Check resource usage',
        command: 'kubectl top pods -l app=nextmcp',
        expectedResult: 'CPU and memory usage'
      },
      {
        step: 4,
        action: 'Scale up if resource constrained',
        command: 'kubectl scale deployment nextmcp-app --replicas=6',
        expectedResult: 'Increased capacity'
      }
    ],
    contacts: ['emergency@nextmcp.com'],
    escalationTime: 1800000 // 30 minutes
  }
};
```

## Tools and Utilities

### Diagnostic Tool Suite
```bash
#!/bin/bash
# tools/nextmcp-diagnostic.sh

COMMAND=$1
NAMESPACE=${NAMESPACE:-"default"}

case $COMMAND in
  "full-check")
    echo "Running full diagnostic check..."
    bash scripts/health-diagnostics.sh
    bash scripts/network-diagnostics.sh
    bash scripts/performance-check.sh
    ;;
    
  "mcp-debug")
    echo "MCP-specific debugging..."
    kubectl logs -l app=nextmcp | grep "mcp" | tail -50
    kubectl exec deployment/nextmcp-app -- npm run mcp:list-servers
    kubectl exec deployment/nextmcp-app -- npm run mcp:test-connections
    ;;
    
  "performance")
    echo "Performance analysis..."
    kubectl top pods -l app=nextmcp
    kubectl exec deployment/prometheus -- promtool query instant 'nextmcp:response_time_p95'
    kubectl exec deployment/prometheus -- promtool query instant 'nextmcp:error_rate'
    ;;
    
  "trace")
    TRACE_ID=$2
    echo "Tracing request ID: $TRACE_ID"
    kubectl logs -l app=nextmcp | grep $TRACE_ID
    # Query Jaeger for distributed trace
    curl "http://jaeger-query:16686/api/traces/$TRACE_ID"
    ;;
    
  *)
    echo "Usage: $0 {full-check|mcp-debug|performance|trace <trace-id>}"
    ;;
esac
```

### Configuration Validator
```typescript
// tools/config-validator.ts
export class ConfigValidator {
  async validateFullConfiguration(): Promise<ValidationReport> {
    const validations = [
      await this.validateMCPServerConfig(),
      await this.validateDatabaseConfig(),
      await this.validateSecurityConfig(),
      await this.validatePerformanceConfig()
    ];
    
    const errors = validations.flatMap(v => v.errors);
    const warnings = validations.flatMap(v => v.warnings);
    
    return {
      valid: errors.length === 0,
      errors,
      warnings,
      summary: this.generateSummary(validations)
    };
  }
  
  private async validateMCPServerConfig(): Promise<ValidationResult> {
    const config = await this.loadConfig('mcp-servers');
    const errors: string[] = [];
    const warnings: string[] = [];
    
    // Check required servers
    const requiredServers = ['filesystem', 'memory-bank', 'knowledge-graph'];
    for (const server of requiredServers) {
      if (!config.servers[server]) {
        errors.push(`Required MCP server '${server}' not configured`);
      }
    }
    
    // Validate connection settings
    for (const [name, serverConfig] of Object.entries(config.servers)) {
      if (serverConfig.timeout < 5000) {
        warnings.push(`Server '${name}' has very low timeout (${serverConfig.timeout}ms)`);
      }
      
      if (!serverConfig.retryAttempts || serverConfig.retryAttempts < 3) {
        warnings.push(`Server '${name}' should have at least 3 retry attempts`);
      }
    }
    
    return { errors, warnings };
  }
}
```

This comprehensive troubleshooting guide provides systematic approaches to diagnosing and resolving common issues in NEXTMCP deployments, along with emergency procedures and escalation paths.