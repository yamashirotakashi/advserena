# Monitoring Setup Implementation Guide

## Overview
This guide provides comprehensive procedures for implementing monitoring, observability, and alerting systems for NEXTMCP using Prometheus, Grafana, ELK Stack, and custom metrics.

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Prometheus Setup](#prometheus-setup)
3. [Grafana Configuration](#grafana-configuration)
4. [ELK Stack Implementation](#elk-stack-implementation)
5. [Custom Metrics](#custom-metrics)
6. [Alert Configuration](#alert-configuration)
7. [Dashboard Templates](#dashboard-templates)

## Architecture Overview

### Monitoring Stack Components
```mermaid
graph TB
    A[NEXTMCP Application] --> B[Prometheus Metrics]
    A --> C[Application Logs]
    A --> D[Distributed Tracing]
    
    B --> E[Prometheus Server]
    C --> F[Filebeat]
    D --> G[Jaeger]
    
    E --> H[Grafana]
    F --> I[Elasticsearch]
    G --> H
    
    I --> J[Kibana]
    E --> K[AlertManager]
    
    H --> L[Dashboards]
    K --> M[Notifications]
```

### Infrastructure Requirements
```yaml
# monitoring/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: monitoring
  labels:
    name: monitoring
    
---
# Resource quotas for monitoring namespace
apiVersion: v1
kind: ResourceQuota
metadata:
  name: monitoring-quota
  namespace: monitoring
spec:
  hard:
    requests.cpu: "2"
    requests.memory: 4Gi
    limits.cpu: "4"
    limits.memory: 8Gi
    persistentvolumeclaims: "10"
```

## Prometheus Setup

### Prometheus Configuration
```yaml
# monitoring/prometheus/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
  namespace: monitoring
data:
  prometheus.yml: |
    global:
      scrape_interval: 15s
      evaluation_interval: 15s
      external_labels:
        cluster: 'nextmcp-cluster'
        
    rule_files:
      - "/etc/prometheus/rules/*.yml"
      
    scrape_configs:
      # NEXTMCP Application
      - job_name: 'nextmcp-app'
        kubernetes_sd_configs:
          - role: pod
            namespaces:
              names:
                - default
                - nextmcp
        relabel_configs:
          - source_labels: [__meta_kubernetes_pod_label_app]
            action: keep
            regex: nextmcp
          - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
            action: keep
            regex: true
          - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_path]
            action: replace
            target_label: __metrics_path__
            regex: (.+)
            
      # Node Exporter
      - job_name: 'node-exporter'
        kubernetes_sd_configs:
          - role: node
        relabel_configs:
          - action: labelmap
            regex: __meta_kubernetes_node_label_(.+)
            
      # Kubernetes API Server
      - job_name: 'kubernetes-apiservers'
        kubernetes_sd_configs:
          - role: endpoints
            namespaces:
              names:
                - default
        scheme: https
        tls_config:
          ca_file: /var/run/secrets/kubernetes.io/serviceaccount/ca.crt
        bearer_token_file: /var/run/secrets/kubernetes.io/serviceaccount/token
        relabel_configs:
          - source_labels: [__meta_kubernetes_namespace, __meta_kubernetes_service_name, __meta_kubernetes_endpoint_port_name]
            action: keep
            regex: default;kubernetes;https
            
      # MCP Servers Monitoring
      - job_name: 'mcp-servers'
        static_configs:
          - targets: ['nextmcp-app:3001']
        metrics_path: /metrics/mcp
        scrape_interval: 30s
        
    alerting:
      alertmanagers:
        - static_configs:
            - targets:
              - alertmanager:9093
```

### Prometheus Deployment
```yaml
# monitoring/prometheus/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: prometheus
  namespace: monitoring
spec:
  replicas: 1
  selector:
    matchLabels:
      app: prometheus
  template:
    metadata:
      labels:
        app: prometheus
    spec:
      serviceAccountName: prometheus
      containers:
      - name: prometheus
        image: prom/prometheus:v2.40.0
        args:
          - '--config.file=/etc/prometheus/prometheus.yml'
          - '--storage.tsdb.path=/prometheus/'
          - '--web.console.libraries=/etc/prometheus/console_libraries'
          - '--web.console.templates=/etc/prometheus/consoles'
          - '--web.enable-lifecycle'
          - '--web.enable-admin-api'
          - '--storage.tsdb.retention.time=30d'
        ports:
        - containerPort: 9090
        resources:
          requests:
            cpu: 100m
            memory: 256Mi
          limits:
            cpu: 500m
            memory: 1Gi
        volumeMounts:
        - name: prometheus-config
          mountPath: /etc/prometheus/
        - name: prometheus-data
          mountPath: /prometheus/
        - name: prometheus-rules
          mountPath: /etc/prometheus/rules/
      volumes:
      - name: prometheus-config
        configMap:
          name: prometheus-config
      - name: prometheus-data
        persistentVolumeClaim:
          claimName: prometheus-pvc
      - name: prometheus-rules
        configMap:
          name: prometheus-rules
```

### Prometheus Rules for NEXTMCP
```yaml
# monitoring/prometheus/rules.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-rules
  namespace: monitoring
data:
  nextmcp.yml: |
    groups:
    - name: nextmcp.rules
      rules:
      # High-level application metrics
      - record: nextmcp:request_rate
        expr: sum(rate(http_requests_total{job="nextmcp-app"}[5m]))
        
      - record: nextmcp:error_rate
        expr: sum(rate(http_requests_total{job="nextmcp-app",status=~"5.."}[5m])) / sum(rate(http_requests_total{job="nextmcp-app"}[5m]))
        
      - record: nextmcp:response_time_p95
        expr: histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{job="nextmcp-app"}[5m])) by (le))
        
      # MCP Server specific metrics
      - record: nextmcp:mcp_server_connections
        expr: sum(mcp_server_connections{job="nextmcp-app"}) by (server_name)
        
      - record: nextmcp:mcp_request_rate
        expr: sum(rate(mcp_requests_total{job="nextmcp-app"}[5m])) by (server_name, method)
        
      - record: nextmcp:mcp_error_rate
        expr: sum(rate(mcp_requests_total{job="nextmcp-app",status="error"}[5m])) by (server_name) / sum(rate(mcp_requests_total{job="nextmcp-app"}[5m])) by (server_name)
        
      # Resource utilization
      - record: nextmcp:memory_usage_percentage
        expr: (process_resident_memory_bytes{job="nextmcp-app"} / on() kube_node_status_allocatable_memory_bytes) * 100
        
      - record: nextmcp:cpu_usage_percentage
        expr: rate(process_cpu_seconds_total{job="nextmcp-app"}[5m]) * 100
```

## Grafana Configuration

### Grafana Deployment
```yaml
# monitoring/grafana/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: grafana
  namespace: monitoring
spec:
  replicas: 1
  selector:
    matchLabels:
      app: grafana
  template:
    metadata:
      labels:
        app: grafana
    spec:
      containers:
      - name: grafana
        image: grafana/grafana:9.3.0
        ports:
        - containerPort: 3000
        env:
        - name: GF_SECURITY_ADMIN_PASSWORD
          valueFrom:
            secretKeyRef:
              name: grafana-secrets
              key: admin-password
        - name: GF_INSTALL_PLUGINS
          value: "grafana-piechart-panel,grafana-worldmap-panel"
        volumeMounts:
        - name: grafana-storage
          mountPath: /var/lib/grafana
        - name: grafana-config
          mountPath: /etc/grafana/provisioning/
        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 200m
            memory: 256Mi
      volumes:
      - name: grafana-storage
        persistentVolumeClaim:
          claimName: grafana-pvc
      - name: grafana-config
        configMap:
          name: grafana-config
```

### Grafana Data Sources Configuration
```yaml
# monitoring/grafana/datasources.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: grafana-config
  namespace: monitoring
data:
  datasources.yaml: |
    apiVersion: 1
    
    datasources:
    - name: Prometheus
      type: prometheus
      access: proxy
      url: http://prometheus:9090
      isDefault: true
      editable: true
      
    - name: Elasticsearch
      type: elasticsearch
      access: proxy
      url: http://elasticsearch:9200
      database: "logstash-*"
      timeField: "@timestamp"
      
    - name: Jaeger
      type: jaeger
      access: proxy
      url: http://jaeger-query:16686
      
  dashboards.yaml: |
    apiVersion: 1
    
    providers:
    - name: 'default'
      orgId: 1
      folder: ''
      type: file
      disableDeletion: false
      updateIntervalSeconds: 10
      allowUiUpdates: true
      options:
        path: /etc/grafana/provisioning/dashboards
```

## ELK Stack Implementation

### Elasticsearch Configuration
```yaml
# monitoring/elasticsearch/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: elasticsearch-config
  namespace: monitoring
data:
  elasticsearch.yml: |
    cluster.name: "nextmcp-logs"
    network.host: 0.0.0.0
    discovery.type: single-node
    xpack.security.enabled: false
    xpack.monitoring.collection.enabled: true
    indices.query.bool.max_clause_count: 10000
    
---
# monitoring/elasticsearch/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: elasticsearch
  namespace: monitoring
spec:
  replicas: 1
  selector:
    matchLabels:
      app: elasticsearch
  template:
    metadata:
      labels:
        app: elasticsearch
    spec:
      containers:
      - name: elasticsearch
        image: docker.elastic.co/elasticsearch/elasticsearch:7.17.0
        ports:
        - containerPort: 9200
        - containerPort: 9300
        env:
        - name: ES_JAVA_OPTS
          value: "-Xms512m -Xmx512m"
        - name: discovery.type
          value: single-node
        volumeMounts:
        - name: elasticsearch-data
          mountPath: /usr/share/elasticsearch/data
        - name: elasticsearch-config
          mountPath: /usr/share/elasticsearch/config/elasticsearch.yml
          subPath: elasticsearch.yml
        resources:
          requests:
            cpu: 200m
            memory: 1Gi
          limits:
            cpu: 1000m
            memory: 2Gi
      volumes:
      - name: elasticsearch-data
        persistentVolumeClaim:
          claimName: elasticsearch-pvc
      - name: elasticsearch-config
        configMap:
          name: elasticsearch-config
```

### Logstash Configuration
```yaml
# monitoring/logstash/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: logstash-config
  namespace: monitoring
data:
  logstash.conf: |
    input {
      beats {
        port => 5044
      }
    }
    
    filter {
      # Parse NEXTMCP application logs
      if [fields][app] == "nextmcp" {
        json {
          source => "message"
        }
        
        # Parse MCP request/response logs
        if [type] == "mcp-request" {
          mutate {
            add_field => { "log_type" => "mcp_request" }
          }
          date {
            match => [ "timestamp", "ISO8601" ]
          }
        }
        
        # Parse application errors
        if [level] == "error" {
          mutate {
            add_field => { "log_type" => "error" }
            add_tag => [ "error" ]
          }
        }
        
        # Geoip for client IPs if present
        if [client_ip] {
          geoip {
            source => "client_ip"
            target => "geoip"
          }
        }
      }
      
      # Parse Kubernetes logs
      if [kubernetes] {
        mutate {
          add_field => { 
            "k8s_namespace" => "%{[kubernetes][namespace]}"
            "k8s_pod" => "%{[kubernetes][pod][name]}"
            "k8s_container" => "%{[kubernetes][container][name]}"
          }
        }
      }
    }
    
    output {
      elasticsearch {
        hosts => ["elasticsearch:9200"]
        index => "nextmcp-logs-%{+YYYY.MM.dd}"
        template_name => "nextmcp"
        template_pattern => "nextmcp-*"
        template => "/usr/share/logstash/templates/nextmcp-template.json"
      }
      
      # Output to stdout for debugging
      stdout {
        codec => rubydebug
      }
    }
    
  nextmcp-template.json: |
    {
      "index_patterns": ["nextmcp-*"],
      "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "index.refresh_interval": "5s"
      },
      "mappings": {
        "properties": {
          "@timestamp": { "type": "date" },
          "level": { "type": "keyword" },
          "message": { "type": "text" },
          "log_type": { "type": "keyword" },
          "mcp_method": { "type": "keyword" },
          "mcp_server": { "type": "keyword" },
          "response_time": { "type": "long" },
          "client_ip": { "type": "ip" },
          "user_id": { "type": "keyword" },
          "k8s_namespace": { "type": "keyword" },
          "k8s_pod": { "type": "keyword" },
          "k8s_container": { "type": "keyword" }
        }
      }
    }
```

### Filebeat Configuration
```yaml
# monitoring/filebeat/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: filebeat-config
  namespace: monitoring
data:
  filebeat.yml: |
    filebeat.inputs:
    - type: container
      paths:
        - /var/log/containers/*nextmcp*.log
      fields:
        app: nextmcp
      fields_under_root: true
      multiline.pattern: '^\d{4}-\d{2}-\d{2}'
      multiline.negate: true
      multiline.match: after
      
    processors:
    - add_kubernetes_metadata:
        host: ${NODE_NAME}
        matchers:
        - logs_path:
            logs_path: "/var/log/containers/"
            
    - drop_fields:
        fields: ["beat", "input", "source", "offset"]
        
    output.logstash:
      hosts: ["logstash:5044"]
      
    logging.level: info
    logging.to_files: true
    logging.files:
      path: /var/log/filebeat
      name: filebeat
      keepfiles: 7
      permissions: 0644
```

## Custom Metrics

### Application Metrics Implementation
```typescript
// metrics/prometheus.metrics.ts
import { register, Counter, Histogram, Gauge } from 'prom-client';

export class PrometheusMetrics {
  // HTTP Request metrics
  public readonly httpRequestsTotal = new Counter({
    name: 'http_requests_total',
    help: 'Total number of HTTP requests',
    labelNames: ['method', 'route', 'status_code']
  });
  
  public readonly httpRequestDuration = new Histogram({
    name: 'http_request_duration_seconds',
    help: 'Duration of HTTP requests in seconds',
    labelNames: ['method', 'route'],
    buckets: [0.1, 0.3, 0.5, 0.7, 1, 3, 5, 7, 10]
  });
  
  // MCP Server metrics
  public readonly mcpRequestsTotal = new Counter({
    name: 'mcp_requests_total',
    help: 'Total number of MCP requests',
    labelNames: ['server_name', 'method', 'status']
  });
  
  public readonly mcpRequestDuration = new Histogram({
    name: 'mcp_request_duration_seconds',
    help: 'Duration of MCP requests in seconds',
    labelNames: ['server_name', 'method'],
    buckets: [0.01, 0.05, 0.1, 0.3, 0.5, 1, 2, 5]
  });
  
  public readonly mcpServerConnections = new Gauge({
    name: 'mcp_server_connections',
    help: 'Number of active MCP server connections',
    labelNames: ['server_name']
  });
  
  // Application-specific metrics
  public readonly activeUsers = new Gauge({
    name: 'nextmcp_active_users',
    help: 'Number of active users'
  });
  
  public readonly featureFlagUsage = new Counter({
    name: 'nextmcp_feature_flag_usage',
    help: 'Feature flag usage counter',
    labelNames: ['flag_name', 'enabled']
  });
  
  public readonly serverDiscoveryAttempts = new Counter({
    name: 'nextmcp_server_discovery_attempts',
    help: 'Number of server discovery attempts',
    labelNames: ['result']
  });
  
  constructor() {
    // Register all metrics
    register.registerMetric(this.httpRequestsTotal);
    register.registerMetric(this.httpRequestDuration);
    register.registerMetric(this.mcpRequestsTotal);
    register.registerMetric(this.mcpRequestDuration);
    register.registerMetric(this.mcpServerConnections);
    register.registerMetric(this.activeUsers);
    register.registerMetric(this.featureFlagUsage);
    register.registerMetric(this.serverDiscoveryAttempts);
  }
  
  // Helper methods for common metric operations
  recordHttpRequest(method: string, route: string, statusCode: number, duration: number): void {
    this.httpRequestsTotal.inc({ method, route, status_code: statusCode.toString() });
    this.httpRequestDuration.observe({ method, route }, duration);
  }
  
  recordMCPRequest(serverName: string, method: string, status: string, duration: number): void {
    this.mcpRequestsTotal.inc({ server_name: serverName, method, status });
    this.mcpRequestDuration.observe({ server_name: serverName, method }, duration);
  }
  
  updateMCPConnections(serverName: string, count: number): void {
    this.mcpServerConnections.set({ server_name: serverName }, count);
  }
  
  recordFeatureFlagUsage(flagName: string, enabled: boolean): void {
    this.featureFlagUsage.inc({ flag_name: flagName, enabled: enabled.toString() });
  }
}
```

### Metrics Middleware
```typescript
// middleware/metrics.middleware.ts
import { Injectable, NestMiddleware } from '@nestjs/common';
import { Request, Response, NextFunction } from 'express';
import { PrometheusMetrics } from '../metrics/prometheus.metrics';

@Injectable()
export class MetricsMiddleware implements NestMiddleware {
  constructor(private readonly metrics: PrometheusMetrics) {}
  
  use(req: Request, res: Response, next: NextFunction) {
    const start = Date.now();
    
    res.on('finish', () => {
      const duration = (Date.now() - start) / 1000;
      const route = req.route?.path || req.path;
      
      this.metrics.recordHttpRequest(
        req.method,
        route,
        res.statusCode,
        duration
      );
    });
    
    next();
  }
}
```

### Custom Business Metrics
```typescript
// metrics/business.metrics.ts
export class BusinessMetrics {
  constructor(private readonly prometheus: PrometheusMetrics) {}
  
  // Track MCP server lifecycle events
  recordServerDiscovery(success: boolean): void {
    this.prometheus.serverDiscoveryAttempts.inc({
      result: success ? 'success' : 'failure'
    });
  }
  
  // Track user engagement
  recordUserAction(action: string, userId: string): void {
    // Custom business logic metrics
    const userActionsCounter = new Counter({
      name: 'nextmcp_user_actions_total',
      help: 'Total user actions',
      labelNames: ['action', 'user_type']
    });
    
    const userType = this.getUserType(userId);
    userActionsCounter.inc({ action, user_type: userType });
  }
  
  // Track feature adoption
  recordFeatureUsage(feature: string, userId: string): void {
    const featureUsageCounter = new Counter({
      name: 'nextmcp_feature_usage_total',
      help: 'Feature usage counter',
      labelNames: ['feature', 'user_segment']
    });
    
    const userSegment = this.getUserSegment(userId);
    featureUsageCounter.inc({ feature, user_segment: userSegment });
  }
  
  private getUserType(userId: string): string {
    // Implementation to determine user type
    return 'regular'; // simplified
  }
  
  private getUserSegment(userId: string): string {
    // Implementation to determine user segment
    return 'default'; // simplified
  }
}
```

## Alert Configuration

### AlertManager Configuration
```yaml
# monitoring/alertmanager/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: alertmanager-config
  namespace: monitoring
data:
  alertmanager.yml: |
    global:
      smtp_smarthost: 'smtp.gmail.com:587'
      smtp_from: 'alerts@nextmcp.com'
      
    templates:
      - '/etc/alertmanager/templates/*.tmpl'
      
    route:
      group_by: ['alertname', 'instance']
      group_wait: 10s
      group_interval: 10s
      repeat_interval: 1h
      receiver: 'web.hook'
      routes:
      - match:
          severity: critical
        receiver: 'critical-alerts'
        group_wait: 1s
        repeat_interval: 5m
      - match:
          severity: warning  
        receiver: 'warning-alerts'
        repeat_interval: 30m
        
    receivers:
    - name: 'web.hook'
      webhook_configs:
      - url: 'http://alertmanager-webhook:5001/'
        
    - name: 'critical-alerts'
      slack_configs:
      - api_url: '${SLACK_WEBHOOK_URL}'
        channel: '#alerts-critical'
        title: 'Critical Alert: {{ .GroupLabels.alertname }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
        
    - name: 'warning-alerts'
      email_configs:
      - to: 'dev-team@nextmcp.com'
        subject: 'Warning Alert: {{ .GroupLabels.alertname }}'
        body: |
          {{ range .Alerts }}
          Alert: {{ .Annotations.summary }}
          Description: {{ .Annotations.description }}
          Severity: {{ .Labels.severity }}
          Instance: {{ .Labels.instance }}
          {{ end }}
```

### Prometheus Alert Rules
```yaml
# monitoring/prometheus/alerts.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-alerts
  namespace: monitoring
data:
  nextmcp-alerts.yml: |
    groups:
    - name: nextmcp-critical
      rules:
      # Application down
      - alert: NextMCPDown
        expr: up{job="nextmcp-app"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "NEXTMCP application is down"
          description: "NEXTMCP application has been down for more than 1 minute"
          
      # High error rate
      - alert: HighErrorRate
        expr: nextmcp:error_rate > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value | humanizePercentage }} for 5 minutes"
          
      # High response time
      - alert: HighResponseTime
        expr: nextmcp:response_time_p95 > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High response time"
          description: "95th percentile response time is {{ $value }}s"
          
      # MCP server connection issues
      - alert: MCPServerConnectionLow
        expr: nextmcp:mcp_server_connections < 1
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "MCP server {{ $labels.server_name }} has low connections"
          description: "MCP server {{ $labels.server_name }} has {{ $value }} connections"
          
      # Memory usage high
      - alert: HighMemoryUsage
        expr: nextmcp:memory_usage_percentage > 85
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage"
          description: "Memory usage is {{ $value }}%"
          
      # Disk space low
      - alert: DiskSpaceLow
        expr: (node_filesystem_free_bytes / node_filesystem_size_bytes) * 100 < 10
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Disk space low on {{ $labels.instance }}"
          description: "Disk space is {{ $value }}% full"
```

## Dashboard Templates

### NEXTMCP Overview Dashboard
```json
{
  "dashboard": {
    "id": null,
    "title": "NEXTMCP Overview",
    "tags": ["nextmcp"],
    "timezone": "browser",
    "panels": [
      {
        "id": 1,
        "title": "Request Rate",
        "type": "stat",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total{job=\"nextmcp-app\"}[5m]))",
            "legendFormat": "Requests/sec"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "unit": "reqps"
          }
        },
        "gridPos": {
          "h": 8,
          "w": 6,
          "x": 0,
          "y": 0
        }
      },
      {
        "id": 2,
        "title": "Error Rate",
        "type": "stat",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total{job=\"nextmcp-app\",status=~\"5..\"}[5m])) / sum(rate(http_requests_total{job=\"nextmcp-app\"}[5m])) * 100",
            "legendFormat": "Error %"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "unit": "percent",
            "thresholds": {
              "steps": [
                {"color": "green", "value": null},
                {"color": "yellow", "value": 1},
                {"color": "red", "value": 5}
              ]
            }
          }
        },
        "gridPos": {
          "h": 8,
          "w": 6,
          "x": 6,
          "y": 0
        }
      },
      {
        "id": 3,
        "title": "Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.50, sum(rate(http_request_duration_seconds_bucket{job=\"nextmcp-app\"}[5m])) by (le))",
            "legendFormat": "50th percentile"
          },
          {
            "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{job=\"nextmcp-app\"}[5m])) by (le))",
            "legendFormat": "95th percentile"
          },
          {
            "expr": "histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket{job=\"nextmcp-app\"}[5m])) by (le))",
            "legendFormat": "99th percentile"
          }
        ],
        "yAxes": [
          {
            "label": "Response Time",
            "unit": "s"
          }
        ],
        "gridPos": {
          "h": 8,
          "w": 12,
          "x": 12,
          "y": 0
        }
      },
      {
        "id": 4,
        "title": "MCP Server Connections",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(mcp_server_connections) by (server_name)",
            "legendFormat": "{{ server_name }}"
          }
        ],
        "gridPos": {
          "h": 8,
          "w": 12,
          "x": 0,
          "y": 8
        }
      },
      {
        "id": 5,
        "title": "Resource Usage",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(process_cpu_seconds_total{job=\"nextmcp-app\"}[5m]) * 100",
            "legendFormat": "CPU %"
          },
          {
            "expr": "(process_resident_memory_bytes{job=\"nextmcp-app\"} / 1024 / 1024)",
            "legendFormat": "Memory MB"
          }
        ],
        "yAxes": [
          {
            "label": "Usage"
          }
        ],
        "gridPos": {
          "h": 8,
          "w": 12,
          "x": 12,
          "y": 8
        }
      }
    ],
    "time": {
      "from": "now-1h",
      "to": "now"
    },
    "refresh": "30s"
  }
}
```

### MCP Server Monitoring Dashboard
```json
{
  "dashboard": {
    "id": null,
    "title": "MCP Server Monitoring",
    "tags": ["nextmcp", "mcp"],
    "panels": [
      {
        "id": 1,
        "title": "MCP Request Rate by Server",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(mcp_requests_total[5m])) by (server_name)",
            "legendFormat": "{{ server_name }}"
          }
        ],
        "gridPos": {
          "h": 8,
          "w": 12,
          "x": 0,
          "y": 0
        }
      },
      {
        "id": 2,
        "title": "MCP Error Rate by Server",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(mcp_requests_total{status=\"error\"}[5m])) by (server_name) / sum(rate(mcp_requests_total[5m])) by (server_name)",
            "legendFormat": "{{ server_name }}"
          }
        ],
        "yAxes": [
          {
            "label": "Error Rate",
            "unit": "percentunit"
          }
        ],
        "gridPos": {
          "h": 8,
          "w": 12,
          "x": 12,
          "y": 0
        }
      },
      {
        "id": 3,
        "title": "MCP Request Duration by Method",
        "type": "heatmap",
        "targets": [
          {
            "expr": "sum(rate(mcp_request_duration_seconds_bucket[5m])) by (le, method)",
            "format": "heatmap",
            "legendFormat": "{{ method }}"
          }
        ],
        "gridPos": {
          "h": 8,
          "w": 24,
          "x": 0,
          "y": 8
        }
      }
    ],
    "time": {
      "from": "now-1h",
      "to": "now"
    },
    "refresh": "30s"
  }
}
```

### Setup Scripts
```bash
#!/bin/bash
# scripts/setup-monitoring.sh

echo "Setting up NEXTMCP monitoring stack..."

# 1. Create monitoring namespace
kubectl apply -f monitoring/namespace.yaml

# 2. Deploy Prometheus
echo "Deploying Prometheus..."
kubectl apply -f monitoring/prometheus/
kubectl wait --for=condition=ready pod -l app=prometheus --timeout=300s

# 3. Deploy Grafana
echo "Deploying Grafana..."
kubectl apply -f monitoring/grafana/
kubectl wait --for=condition=ready pod -l app=grafana --timeout=300s

# 4. Deploy ELK Stack
echo "Deploying ELK Stack..."
kubectl apply -f monitoring/elasticsearch/
kubectl apply -f monitoring/logstash/
kubectl apply -f monitoring/kibana/
kubectl apply -f monitoring/filebeat/

# 5. Deploy AlertManager
echo "Deploying AlertManager..."
kubectl apply -f monitoring/alertmanager/
kubectl wait --for=condition=ready pod -l app=alertmanager --timeout=300s

# 6. Import Grafana dashboards
echo "Importing Grafana dashboards..."
bash scripts/import-grafana-dashboards.sh

# 7. Configure Kibana index patterns
echo "Configuring Kibana..."
bash scripts/setup-kibana.sh

echo "Monitoring stack deployment completed!"
echo "Access URLs:"
echo "Grafana: http://grafana.monitoring.svc.cluster.local:3000"
echo "Prometheus: http://prometheus.monitoring.svc.cluster.local:9090"
echo "Kibana: http://kibana.monitoring.svc.cluster.local:5601"
```

This comprehensive monitoring setup guide provides all the necessary configurations and procedures for implementing robust observability for NEXTMCP.