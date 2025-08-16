# NextMCP 監視・ログアーキテクチャ設計書

## 概要

NextMCPの監視システムは、Prometheus + Grafanaによるメトリクス監視と、ELK Stackによる構造化ログ分析を組み合わせた包括的な観測可能性基盤です。プロアクティブなアラート、詳細なSLO/SLI監視、リアルタイムダッシュボードにより、高い可用性と迅速な問題解決を実現します。

## 監視アーキテクチャ全体図

```mermaid
graph TB
    subgraph "NextMCP Application"
        APP[Application Core]
        METRICS[Metrics Collector]
        LOGGER[Structured Logger]
        TRACER[Distributed Tracer]
    end
    
    subgraph "Metrics Pipeline"
        PROM[Prometheus]
        PUSHGW[Push Gateway]
        AM[Alert Manager]
        GRAFANA[Grafana]
    end
    
    subgraph "Logging Pipeline"
        BEATS[Filebeat/Metricbeat]
        LOGSTASH[Logstash]
        ES[Elasticsearch]
        KIBANA[Kibana]
    end
    
    subgraph "Tracing Pipeline"
        JAEGER[Jaeger]
        JAEGER_COLLECTOR[Jaeger Collector]
        JAEGER_QUERY[Jaeger Query]
    end
    
    subgraph "Alerting & Notification"
        SLACK[Slack]
        EMAIL[Email]
        PAGER[PagerDuty]
        WEBHOOK[Webhooks]
    end
    
    subgraph "External Monitoring"
        UPTIME[Uptime Monitoring]
        SYNTHETICS[Synthetic Tests]
        RUM[Real User Monitoring]
    end
    
    APP --> METRICS
    APP --> LOGGER
    APP --> TRACER
    
    METRICS --> PROM
    METRICS --> PUSHGW
    PUSHGW --> PROM
    
    PROM --> AM
    PROM --> GRAFANA
    
    LOGGER --> BEATS
    BEATS --> LOGSTASH
    LOGSTASH --> ES
    ES --> KIBANA
    
    TRACER --> JAEGER_COLLECTOR
    JAEGER_COLLECTOR --> JAEGER
    JAEGER --> JAEGER_QUERY
    
    AM --> SLACK
    AM --> EMAIL
    AM --> PAGER
    AM --> WEBHOOK
    
    GRAFANA --> UPTIME
    GRAFANA --> SYNTHETICS
    GRAFANA --> RUM
```

## メトリクス設計（Prometheus + Grafana）

### メトリクス分類とラベル戦略

```typescript
// メトリクス定義
interface MetricsRegistry {
  // Infrastructure Metrics
  systemMetrics: SystemMetrics;
  
  // Application Metrics
  applicationMetrics: ApplicationMetrics;
  
  // Business Metrics
  businessMetrics: BusinessMetrics;
  
  // Security Metrics
  securityMetrics: SecurityMetrics;
}

type SystemMetrics = {
  // CPU使用率
  cpu_usage_percent: Gauge;
  
  // メモリ使用量
  memory_usage_bytes: Gauge;
  memory_usage_percent: Gauge;
  
  // ディスクI/O
  disk_io_read_bytes_total: Counter;
  disk_io_write_bytes_total: Counter;
  
  // ネットワークI/O
  network_received_bytes_total: Counter;
  network_transmitted_bytes_total: Counter;
  
  // ファイルディスクリプタ
  file_descriptors_open: Gauge;
  file_descriptors_max: Gauge;
}

type ApplicationMetrics = {
  // リクエスト処理
  http_requests_total: Counter;
  http_request_duration_seconds: Histogram;
  http_requests_in_flight: Gauge;
  
  // MCP操作
  mcp_requests_total: Counter;
  mcp_request_duration_seconds: Histogram;
  mcp_proxy_requests_total: Counter;
  mcp_server_errors_total: Counter;
  
  // Feature Flag評価
  feature_flag_evaluations_total: Counter;
  feature_flag_evaluation_duration_seconds: Histogram;
  feature_flag_cache_hits_total: Counter;
  feature_flag_cache_misses_total: Counter;
  
  // LSP処理
  lsp_operations_total: Counter;
  lsp_operation_duration_seconds: Histogram;
  lsp_analysis_queue_size: Gauge;
}
```

### 共通ラベル戦略

```yaml
# 共通ラベル体系
labels:
  # Infrastructure Labels
  environment: ["development", "staging", "production"]
  region: ["us-west-2", "eu-west-1", "ap-northeast-1"]
  availability_zone: ["a", "b", "c"]
  instance_id: "i-1234567890abcdef0"
  
  # Application Labels
  service: "nextmcp"
  version: "1.0.0"
  component: ["router", "proxy", "lsp", "feature-flags"]
  
  # Business Labels
  client_type: ["claude-code", "claude-desktop", "api"]
  user_segment: ["beta", "premium", "standard"]
  feature_flag: "enhanced-lsp"
  
  # Request Labels
  endpoint: "/api/v1/mcp/proxy"
  method: ["GET", "POST", "PUT", "DELETE"]
  status_code: ["200", "400", "500"]
  
  # MCP Specific Labels
  mcp_server: ["filesystem", "memory-bank", "zen"]
  mcp_operation: ["list_resources", "read_resource", "call_tool"]
```

### Prometheusメトリクス実装

```typescript
import { Registry, Counter, Histogram, Gauge } from 'prom-client';

class NextMCPMetrics {
  private registry: Registry;
  
  // HTTP メトリクス
  public readonly httpRequestsTotal: Counter<string>;
  public readonly httpRequestDuration: Histogram<string>;
  public readonly httpRequestsInFlight: Gauge<string>;
  
  // MCP メトリクス
  public readonly mcpRequestsTotal: Counter<string>;
  public readonly mcpRequestDuration: Histogram<string>;
  public readonly mcpServerErrors: Counter<string>;
  
  // Feature Flag メトリクス
  public readonly featureFlagEvaluations: Counter<string>;
  public readonly featureFlagEvaluationDuration: Histogram<string>;
  public readonly featureFlagCacheHits: Counter<string>;
  
  constructor() {
    this.registry = new Registry();
    
    // HTTP メトリクス初期化
    this.httpRequestsTotal = new Counter({
      name: 'nextmcp_http_requests_total',
      help: 'Total number of HTTP requests',
      labelNames: ['method', 'endpoint', 'status_code', 'client_type'],
      registers: [this.registry]
    });
    
    this.httpRequestDuration = new Histogram({
      name: 'nextmcp_http_request_duration_seconds',
      help: 'HTTP request duration in seconds',
      labelNames: ['method', 'endpoint', 'client_type'],
      buckets: [0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
      registers: [this.registry]
    });
    
    // MCP メトリクス初期化
    this.mcpRequestsTotal = new Counter({
      name: 'nextmcp_mcp_requests_total',
      help: 'Total number of MCP requests',
      labelNames: ['mcp_server', 'operation', 'status'],
      registers: [this.registry]
    });
    
    this.mcpRequestDuration = new Histogram({
      name: 'nextmcp_mcp_request_duration_seconds',
      help: 'MCP request duration in seconds',
      labelNames: ['mcp_server', 'operation'],
      buckets: [0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5],
      registers: [this.registry]
    });
    
    // Feature Flag メトリクス初期化
    this.featureFlagEvaluations = new Counter({
      name: 'nextmcp_feature_flag_evaluations_total',
      help: 'Total number of feature flag evaluations',
      labelNames: ['flag_name', 'result', 'client_type'],
      registers: [this.registry]
    });
  }
  
  // メトリクス記録ヘルパー
  recordHttpRequest(method: string, endpoint: string, statusCode: number, duration: number, clientType: string) {
    const labels = { method, endpoint, status_code: statusCode.toString(), client_type: clientType };
    this.httpRequestsTotal.inc(labels);
    this.httpRequestDuration.observe(labels, duration);
  }
  
  recordMCPRequest(server: string, operation: string, status: string, duration: number) {
    const labels = { mcp_server: server, operation, status };
    this.mcpRequestsTotal.inc(labels);
    this.mcpRequestDuration.observe({ mcp_server: server, operation }, duration);
  }
  
  recordFeatureFlagEvaluation(flagName: string, result: boolean, clientType: string, duration: number) {
    const labels = { flag_name: flagName, result: result.toString(), client_type: clientType };
    this.featureFlagEvaluations.inc(labels);
    this.featureFlagEvaluationDuration.observe({ flag_name: flagName }, duration);
  }
}
```

## 構造化ログ設計（ELK Stack）

### ログ構造定義

```typescript
// ベースログ構造
interface BaseLog {
  // 必須フィールド
  timestamp: string;        // ISO 8601形式
  level: LogLevel;         // debug, info, warn, error, fatal
  message: string;         // 人間が読めるメッセージ
  service: string;         // "nextmcp"
  version: string;         // アプリケーションバージョン
  
  // コンテキスト情報
  environment: string;     // development, staging, production
  region?: string;         // AWS region
  instance_id?: string;    // インスタンス識別子
  
  // リクエストコンテキスト
  request_id?: string;     // リクエスト追跡ID
  session_id?: string;     // セッション識別子
  user_id?: string;        // ユーザー識別子（可能な場合）
  
  // パフォーマンス情報
  duration_ms?: number;    // 処理時間（ミリ秒）
  
  // 構造化データ
  data?: Record<string, any>;  // 追加のコンテキストデータ
  
  // エラー情報
  error?: ErrorInfo;
}

type LogLevel = 'debug' | 'info' | 'warn' | 'error' | 'fatal';

type ErrorInfo = {
  name: string;           // エラー名
  message: string;        // エラーメッセージ
  stack?: string;         // スタックトレース
  code?: string;          // エラーコード
  cause?: ErrorInfo;      // 原因エラー
}
```

### 特定用途ログ形式

```typescript
// HTTP リクエストログ
interface HttpRequestLog extends BaseLog {
  type: 'http_request';
  http: {
    method: string;
    url: string;
    status_code: number;
    user_agent?: string;
    remote_addr?: string;
    request_size_bytes?: number;
    response_size_bytes?: number;
  };
}

// MCP 操作ログ
interface MCPOperationLog extends BaseLog {
  type: 'mcp_operation';
  mcp: {
    server: string;
    operation: string;
    parameters?: Record<string, any>;
    result_status: 'success' | 'error';
    proxy_duration_ms?: number;
    server_duration_ms?: number;
  };
}

// Feature Flag評価ログ
interface FeatureFlagLog extends BaseLog {
  type: 'feature_flag_evaluation';
  feature_flag: {
    name: string;
    result: boolean;
    variant?: string;
    evaluation_context: EvaluationContext;
    cache_hit: boolean;
    rules_evaluated: string[];
  };
}

// セキュリティイベントログ
interface SecurityEventLog extends BaseLog {
  type: 'security_event';
  security: {
    event_type: 'authentication' | 'authorization' | 'rate_limit' | 'suspicious_activity';
    user_id?: string;
    source_ip?: string;
    user_agent?: string;
    result: 'success' | 'failure' | 'blocked';
    details?: Record<string, any>;
  };
}
```

### ログ収集・処理パイプライン

```yaml
# filebeat.yml
filebeat.inputs:
- type: log
  paths:
    - /var/log/nextmcp/*.log
  fields:
    service: nextmcp
    environment: ${ENVIRONMENT}
  json.keys_under_root: true
  json.add_error_key: true

output.logstash:
  hosts: ["logstash:5044"]

processors:
- add_host_metadata:
    when.not.contains.tags: forwarded
- add_docker_metadata: ~
```

```ruby
# logstash.conf
input {
  beats {
    port => 5044
  }
}

filter {
  # タイムスタンプ正規化
  date {
    match => [ "timestamp", "ISO8601" ]
    target => "@timestamp"
  }
  
  # GeoIP情報追加（セキュリティログ）
  if [type] == "security_event" and [security][source_ip] {
    geoip {
      source => "[security][source_ip]"
      target => "geoip"
    }
  }
  
  # ユーザーエージェント解析
  if [http][user_agent] {
    useragent {
      source => "[http][user_agent]"
      target => "user_agent_parsed"
    }
  }
  
  # エラーレベルに基づく追加処理
  if [level] == "error" or [level] == "fatal" {
    mutate {
      add_tag => [ "needs_attention" ]
    }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    index => "nextmcp-logs-%{+YYYY.MM.dd}"
  }
  
  # クリティカルエラーはSlackにも送信
  if "needs_attention" in [tags] {
    http {
      url => "${SLACK_WEBHOOK_URL}"
      http_method => "post"
      content_type => "application/json"
      format => "json"
      mapping => {
        "text" => "🚨 NextMCP %{level}: %{message}"
        "channel" => "#alerts"
      }
    }
  }
}
```

## SLO/SLI定義とダッシュボード

### Service Level Objectives (SLO)

```yaml
slos:
  # 可用性SLO
  availability:
    objective: 99.9%
    measurement_window: 30d
    sli_definition: |
      (http_requests_total{status_code!~"5.."} / http_requests_total) * 100
    
  # レスポンス時間SLO
  latency:
    p95_latency:
      objective: 100ms
      measurement_window: 24h
      sli_definition: |
        histogram_quantile(0.95, rate(nextmcp_http_request_duration_seconds_bucket[5m]))
    
    p99_latency:
      objective: 250ms
      measurement_window: 24h
      sli_definition: |
        histogram_quantile(0.99, rate(nextmcp_http_request_duration_seconds_bucket[5m]))
  
  # エラー率SLO
  error_rate:
    objective: 0.1%
    measurement_window: 24h
    sli_definition: |
      (rate(http_requests_total{status_code=~"5.."}[5m]) / rate(http_requests_total[5m])) * 100
  
  # MCP プロキシ可用性
  mcp_proxy_availability:
    objective: 99.95%
    measurement_window: 24h
    sli_definition: |
      (nextmcp_mcp_requests_total{status="success"} / nextmcp_mcp_requests_total) * 100
```

### Grafanaダッシュボード設計

```json
{
  "dashboard": {
    "title": "NextMCP - Production Overview",
    "panels": [
      {
        "title": "Request Rate & Error Rate",
        "type": "stat",
        "targets": [
          {
            "expr": "rate(nextmcp_http_requests_total[5m])",
            "legendFormat": "Requests/sec"
          },
          {
            "expr": "(rate(nextmcp_http_requests_total{status_code=~\"5..\"}[5m]) / rate(nextmcp_http_requests_total[5m])) * 100",
            "legendFormat": "Error Rate %"
          }
        ]
      },
      {
        "title": "Response Time Distribution",
        "type": "heatmap",
        "targets": [
          {
            "expr": "rate(nextmcp_http_request_duration_seconds_bucket[5m])",
            "legendFormat": "{{le}}"
          }
        ]
      },
      {
        "title": "MCP Server Status",
        "type": "table",
        "targets": [
          {
            "expr": "up{job=\"nextmcp-mcp-servers\"}",
            "format": "table"
          }
        ]
      },
      {
        "title": "Feature Flag Usage",
        "type": "piechart",
        "targets": [
          {
            "expr": "increase(nextmcp_feature_flag_evaluations_total[1h])",
            "legendFormat": "{{flag_name}}"
          }
        ]
      }
    ]
  }
}
```

## アラート設計

### アラートルール定義

```yaml
# prometheus-alerts.yml
groups:
- name: nextmcp.rules
  rules:
  # 高エラー率アラート
  - alert: HighErrorRate
    expr: (rate(nextmcp_http_requests_total{status_code=~"5.."}[5m]) / rate(nextmcp_http_requests_total[5m])) * 100 > 1
    for: 2m
    labels:
      severity: critical
      service: nextmcp
    annotations:
      summary: "High error rate detected"
      description: "Error rate is {{ $value }}% over the last 5 minutes"
      runbook_url: "https://docs.nextmcp.com/runbooks/high-error-rate"
  
  # 高レスポンス時間アラート
  - alert: HighLatency
    expr: histogram_quantile(0.95, rate(nextmcp_http_request_duration_seconds_bucket[5m])) > 0.1
    for: 5m
    labels:
      severity: warning
      service: nextmcp
    annotations:
      summary: "High latency detected"
      description: "95th percentile latency is {{ $value }}s"
  
  # MCPサーバーダウン
  - alert: MCPServerDown
    expr: up{job="nextmcp-mcp-servers"} == 0
    for: 30s
    labels:
      severity: critical
      service: nextmcp
    annotations:
      summary: "MCP server {{ $labels.instance }} is down"
      description: "MCP server {{ $labels.mcp_server }} has been down for more than 30 seconds"
  
  # Feature Flag評価エラー
  - alert: FeatureFlagEvaluationError
    expr: increase(nextmcp_feature_flag_evaluation_errors_total[5m]) > 10
    for: 1m
    labels:
      severity: warning
      service: nextmcp
    annotations:
      summary: "Feature flag evaluation errors"
      description: "{{ $value }} feature flag evaluation errors in the last 5 minutes"
  
  # リソース使用量アラート
  - alert: HighMemoryUsage
    expr: (process_resident_memory_bytes / node_memory_MemTotal_bytes) * 100 > 80
    for: 5m
    labels:
      severity: warning
      service: nextmcp
    annotations:
      summary: "High memory usage"
      description: "Memory usage is {{ $value }}%"
  
  - alert: HighCPUUsage
    expr: rate(process_cpu_seconds_total[5m]) * 100 > 80
    for: 5m
    labels:
      severity: warning
      service: nextmcp
    annotations:
      summary: "High CPU usage"
      description: "CPU usage is {{ $value }}%"
```

### アラート通知設定

```yaml
# alertmanager.yml
global:
  slack_api_url: '${SLACK_WEBHOOK_URL}'

route:
  group_by: ['alertname', 'severity']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 12h
  receiver: 'default-receiver'
  routes:
  - match:
      severity: critical
    receiver: 'critical-alerts'
  - match:
      severity: warning
    receiver: 'warning-alerts'

receivers:
- name: 'default-receiver'
  slack_configs:
  - channel: '#alerts'
    title: 'NextMCP Alert'
    text: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'

- name: 'critical-alerts'
  slack_configs:
  - channel: '#critical-alerts'
    title: '🚨 CRITICAL: NextMCP Alert'
    text: '{{ range .Alerts }}{{ .Annotations.summary }}\n{{ .Annotations.description }}{{ end }}'
  pagerduty_configs:
  - routing_key: '${PAGERDUTY_KEY}'
    description: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'

- name: 'warning-alerts'
  slack_configs:
  - channel: '#alerts'
    title: '⚠️ WARNING: NextMCP Alert'
    text: '{{ range .Alerts }}{{ .Annotations.summary }}\n{{ .Annotations.description }}{{ end }}'
```

## パフォーマンス監視

### アプリケーション監視メトリクス

```typescript
class PerformanceMonitor {
  private metrics: NextMCPMetrics;
  
  // リクエスト処理時間の監視
  async monitorRequestPerformance<T>(
    operation: string,
    request: () => Promise<T>,
    labels: Record<string, string> = {}
  ): Promise<T> {
    const startTime = process.hrtime.bigint();
    const timer = this.metrics.httpRequestDuration.startTimer(labels);
    
    try {
      const result = await request();
      
      // 成功メトリクス記録
      this.metrics.httpRequestsTotal.inc({ ...labels, status: 'success' });
      
      return result;
    } catch (error) {
      // エラーメトリクス記録
      this.metrics.httpRequestsTotal.inc({ ...labels, status: 'error' });
      this.metrics.httpRequestErrors.inc({ ...labels, error_type: error.constructor.name });
      
      throw error;
    } finally {
      const endTime = process.hrtime.bigint();
      const duration = Number(endTime - startTime) / 1e9; // 秒に変換
      
      timer();
      
      // 詳細パフォーマンスログ
      logger.info('Operation completed', {
        operation,
        duration_ms: duration * 1000,
        labels
      });
    }
  }
  
  // リソース使用量監視
  startResourceMonitoring(): void {
    setInterval(() => {
      const memUsage = process.memoryUsage();
      const cpuUsage = process.cpuUsage();
      
      // メモリメトリクス
      this.metrics.memoryUsageBytes.set({ type: 'rss' }, memUsage.rss);
      this.metrics.memoryUsageBytes.set({ type: 'heap_used' }, memUsage.heapUsed);
      this.metrics.memoryUsageBytes.set({ type: 'heap_total' }, memUsage.heapTotal);
      this.metrics.memoryUsageBytes.set({ type: 'external' }, memUsage.external);
      
      // CPUメトリクス
      this.metrics.cpuUsageSeconds.set({ type: 'user' }, cpuUsage.user / 1e6);
      this.metrics.cpuUsageSeconds.set({ type: 'system' }, cpuUsage.system / 1e6);
      
    }, 5000); // 5秒間隔
  }
}
```

## ログ分析とアラート

### Elasticsearchインデックス設計

```json
{
  "nextmcp-logs": {
    "mappings": {
      "properties": {
        "timestamp": { "type": "date" },
        "level": { "type": "keyword" },
        "message": { "type": "text" },
        "service": { "type": "keyword" },
        "version": { "type": "keyword" },
        "environment": { "type": "keyword" },
        "request_id": { "type": "keyword" },
        "user_id": { "type": "keyword" },
        "duration_ms": { "type": "long" },
        "type": { "type": "keyword" },
        "http": {
          "properties": {
            "method": { "type": "keyword" },
            "url": { "type": "keyword" },
            "status_code": { "type": "integer" },
            "user_agent": { "type": "text" }
          }
        },
        "mcp": {
          "properties": {
            "server": { "type": "keyword" },
            "operation": { "type": "keyword" },
            "result_status": { "type": "keyword" }
          }
        },
        "error": {
          "properties": {
            "name": { "type": "keyword" },
            "message": { "type": "text" },
            "stack": { "type": "text" }
          }
        }
      }
    }
  }
}
```

### Kibanaダッシュボードとアラート

```json
{
  "kibana_dashboard": {
    "title": "NextMCP Operational Dashboard",
    "visualizations": [
      {
        "title": "Error Rate Trend",
        "type": "line",
        "query": {
          "bool": {
            "filter": [
              { "term": { "service": "nextmcp" } },
              { "term": { "level": "error" } }
            ]
          }
        }
      },
      {
        "title": "Top Error Messages",
        "type": "data_table",
        "query": {
          "bool": {
            "filter": [
              { "term": { "level": "error" } }
            ]
          }
        },
        "aggregations": {
          "top_errors": {
            "terms": {
              "field": "error.name",
              "size": 10
            }
          }
        }
      },
      {
        "title": "Request Volume by Endpoint",
        "type": "pie",
        "query": {
          "bool": {
            "filter": [
              { "term": { "type": "http_request" } }
            ]
          }
        }
      }
    ]
  }
}
```

## 運用・保守

### 監視システムの保守手順

```bash
#!/bin/bash
# monitoring-maintenance.sh

# Prometheus データ保持期間管理
prometheus_cleanup() {
  echo "Cleaning up Prometheus data older than 30 days..."
  find /prometheus/data -name "*.db" -mtime +30 -delete
}

# Elasticsearch インデックス管理
elasticsearch_cleanup() {
  echo "Managing Elasticsearch indices..."
  
  # 30日以上古いインデックスを削除
  curl -X DELETE "elasticsearch:9200/nextmcp-logs-$(date -d '30 days ago' +%Y.%m.%d)"
  
  # インデックステンプレート更新
  curl -X PUT "elasticsearch:9200/_template/nextmcp-logs" \
    -H "Content-Type: application/json" \
    -d @elasticsearch-template.json
}

# Grafanaダッシュボードバックアップ
grafana_backup() {
  echo "Backing up Grafana dashboards..."
  
  mkdir -p /backup/grafana/$(date +%Y%m%d)
  
  # すべてのダッシュボードをエクスポート
  for dashboard_uid in $(grafana-cli admin export-dashboard); do
    curl -H "Authorization: Bearer $GRAFANA_API_KEY" \
      "http://grafana:3000/api/dashboards/uid/$dashboard_uid" \
      > "/backup/grafana/$(date +%Y%m%d)/$dashboard_uid.json"
  done
}

# ヘルスチェック
health_check() {
  echo "Performing health check..."
  
  # Prometheus健全性確認
  if ! curl -f http://prometheus:9090/-/healthy; then
    echo "❌ Prometheus is unhealthy"
    exit 1
  fi
  
  # Elasticsearch健全性確認
  if ! curl -f http://elasticsearch:9200/_health; then
    echo "❌ Elasticsearch is unhealthy"
    exit 1
  fi
  
  # Grafana健全性確認
  if ! curl -f http://grafana:3000/api/health; then
    echo "❌ Grafana is unhealthy"
    exit 1
  fi
  
  echo "✅ All monitoring services are healthy"
}

# メイン実行
case "$1" in
  cleanup)
    prometheus_cleanup
    elasticsearch_cleanup
    ;;
  backup)
    grafana_backup
    ;;
  health)
    health_check
    ;;
  *)
    echo "Usage: $0 {cleanup|backup|health}"
    exit 1
    ;;
esac
```

---

**更新履歴**
- 2025-01-15: 初版作成
- 次回更新予定: Phase 1実装完了後の監視設定最適化