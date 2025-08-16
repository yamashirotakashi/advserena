# Deployment Implementation Guide

## Overview
This guide provides comprehensive procedures for deploying NEXTMCP across different environments with phase-based rollout strategies.

## Table of Contents
1. [Deployment Architecture](#deployment-architecture)
2. [Phase-Based Deployment](#phase-based-deployment)
3. [Feature Flag Management](#feature-flag-management)
4. [Canary Deployment](#canary-deployment)
5. [Rollback Procedures](#rollback-procedures)
6. [Production Readiness](#production-readiness)

## Deployment Architecture

### Environment Structure
```yaml
# environments/development.yml
apiVersion: v1
kind: ConfigMap
metadata:
  name: nextmcp-dev-config
data:
  NODE_ENV: "development"
  MCP_SERVERS_MAX: "10"
  LOG_LEVEL: "debug"
  FEATURE_FLAGS: |
    server-discovery: true
    advanced-protocols: false
    ui-v2: true

---
# environments/staging.yml
apiVersion: v1
kind: ConfigMap
metadata:
  name: nextmcp-staging-config
data:
  NODE_ENV: "staging"
  MCP_SERVERS_MAX: "50"
  LOG_LEVEL: "info"
  FEATURE_FLAGS: |
    server-discovery: true
    advanced-protocols: true
    ui-v2: true

---
# environments/production.yml
apiVersion: v1
kind: ConfigMap
metadata:
  name: nextmcp-prod-config
data:
  NODE_ENV: "production"
  MCP_SERVERS_MAX: "500"
  LOG_LEVEL: "warn"
  FEATURE_FLAGS: |
    server-discovery: true
    advanced-protocols: false
    ui-v2: false
```

### Infrastructure Components
```dockerfile
# Dockerfile.production
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

FROM node:18-alpine AS runtime
WORKDIR /app
COPY --from=builder /app/node_modules ./node_modules
COPY . .
RUN npm run build

EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD node health-check.js

CMD ["node", "dist/main.js"]
```

```yaml
# docker-compose.production.yml
version: '3.8'
services:
  nextmcp-app:
    build:
      context: .
      dockerfile: Dockerfile.production
    ports:
      - "${PORT:-3000}:3000"
    environment:
      - NODE_ENV=production
    volumes:
      - ./config:/app/config:ro
    restart: unless-stopped
    
  nextmcp-redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis-data:/data
    restart: unless-stopped
    
  nextmcp-postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: nextmcp
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres-data:/var/lib/postgresql/data
    restart: unless-stopped

volumes:
  redis-data:
  postgres-data:
```

## Phase-Based Deployment

### Phase 1: Infrastructure Setup
```bash
#!/bin/bash
# scripts/deploy-phase-1.sh

echo "=== Phase 1: Infrastructure Setup ==="

# 1. Verify prerequisites
echo "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || { echo "Docker required" >&2; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "kubectl required" >&2; exit 1; }

# 2. Setup namespace
kubectl create namespace nextmcp --dry-run=client -o yaml | kubectl apply -f -

# 3. Apply base configurations
kubectl apply -f k8s/configmaps/
kubectl apply -f k8s/secrets/
kubectl apply -f k8s/storage/

# 4. Deploy databases
echo "Deploying databases..."
kubectl apply -f k8s/postgres/
kubectl apply -f k8s/redis/

# 5. Wait for databases to be ready
kubectl wait --for=condition=ready pod -l app=postgres --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis --timeout=300s

# 6. Run database migrations
kubectl run migration-job --image=nextmcp:latest --rm -it --restart=Never \
  --command -- npm run migrate:up

echo "Phase 1 deployment completed successfully"
```

### Phase 2: Core Services Deployment
```bash
#!/bin/bash
# scripts/deploy-phase-2.sh

echo "=== Phase 2: Core Services Deployment ==="

# 1. Build and push container image
echo "Building application image..."
docker build -t nextmcp:${BUILD_VERSION} .
docker tag nextmcp:${BUILD_VERSION} ${REGISTRY}/nextmcp:${BUILD_VERSION}
docker push ${REGISTRY}/nextmcp:${BUILD_VERSION}

# 2. Deploy core application with feature flags disabled
echo "Deploying core application..."
envsubst < k8s/deployment.yaml | kubectl apply -f -

# 3. Deploy services
kubectl apply -f k8s/services/

# 4. Deploy ingress
kubectl apply -f k8s/ingress/

# 5. Verify deployment
kubectl rollout status deployment/nextmcp-app --timeout=600s

# 6. Run health checks
bash scripts/health-check-deployment.sh

echo "Phase 2 deployment completed successfully"
```

### Phase 3: Feature Rollout
```bash
#!/bin/bash
# scripts/deploy-phase-3.sh

echo "=== Phase 3: Feature Rollout ==="

# 1. Enable basic features gradually
echo "Enabling server-discovery feature..."
kubectl patch configmap nextmcp-config --patch '{
  "data": {
    "FEATURE_FLAGS": "server-discovery: true\nadvanced-protocols: false\nui-v2: false"
  }
}'

# 2. Restart pods to pick up new config
kubectl rollout restart deployment/nextmcp-app

# 3. Monitor feature usage
echo "Monitoring feature usage for 10 minutes..."
bash scripts/monitor-feature-usage.sh --feature=server-discovery --duration=600

# 4. If successful, enable advanced features
if [ $? -eq 0 ]; then
  echo "Enabling advanced-protocols feature..."
  kubectl patch configmap nextmcp-config --patch '{
    "data": {
      "FEATURE_FLAGS": "server-discovery: true\nadvanced-protocols: true\nui-v2: false"
    }
  }'
  kubectl rollout restart deployment/nextmcp-app
fi

echo "Phase 3 deployment completed successfully"
```

## Feature Flag Management

### Feature Flag Configuration
```typescript
// config/feature-flags.ts
export interface FeatureFlagConfig {
  name: string;
  enabled: boolean;
  rolloutPercentage: number;
  conditions?: FeatureFlagCondition[];
  dependencies?: string[];
}

export const FEATURE_FLAGS: Record<string, FeatureFlagConfig> = {
  'server-discovery': {
    name: 'server-discovery',
    enabled: true,
    rolloutPercentage: 100,
    conditions: [],
    dependencies: []
  },
  'advanced-protocols': {
    name: 'advanced-protocols',
    enabled: false,
    rolloutPercentage: 0,
    conditions: [
      {
        type: 'user-segment',
        value: 'beta-testers'
      }
    ],
    dependencies: ['server-discovery']
  },
  'ui-v2': {
    name: 'ui-v2',
    enabled: false,
    rolloutPercentage: 10,
    conditions: [
      {
        type: 'environment',
        value: 'staging'
      }
    ],
    dependencies: []
  }
};
```

### Feature Flag Service
```typescript
// services/feature-flag.service.ts
export class FeatureFlagService {
  private flags: Map<string, FeatureFlagConfig> = new Map();
  
  constructor(private config: FeatureFlagConfig[]) {
    config.forEach(flag => this.flags.set(flag.name, flag));
  }
  
  async isEnabled(
    flagName: string, 
    context?: FeatureFlagContext
  ): Promise<boolean> {
    const flag = this.flags.get(flagName);
    if (!flag) return false;
    
    // Check base enabled state
    if (!flag.enabled) return false;
    
    // Check dependencies
    for (const dependency of flag.dependencies || []) {
      if (!await this.isEnabled(dependency, context)) {
        return false;
      }
    }
    
    // Check conditions
    if (!this.evaluateConditions(flag.conditions, context)) {
      return false;
    }
    
    // Check rollout percentage
    return this.checkRolloutPercentage(flag.rolloutPercentage, context);
  }
  
  async updateFlag(
    flagName: string, 
    updates: Partial<FeatureFlagConfig>
  ): Promise<void> {
    const flag = this.flags.get(flagName);
    if (!flag) throw new Error(`Feature flag ${flagName} not found`);
    
    const updatedFlag = { ...flag, ...updates };
    this.flags.set(flagName, updatedFlag);
    
    // Persist to configuration store
    await this.persistFlag(updatedFlag);
    
    // Notify other instances
    await this.broadcastFlagUpdate(flagName, updatedFlag);
  }
}
```

### Dynamic Feature Flag Updates
```bash
#!/bin/bash
# scripts/update-feature-flag.sh

FEATURE_FLAG=$1
ACTION=$2
VALUE=$3

case $ACTION in
  "enable")
    kubectl patch configmap nextmcp-config --patch "{
      \"data\": {
        \"FEATURE_FLAG_${FEATURE_FLAG}_ENABLED\": \"true\"
      }
    }"
    ;;
  "disable")
    kubectl patch configmap nextmcp-config --patch "{
      \"data\": {
        \"FEATURE_FLAG_${FEATURE_FLAG}_ENABLED\": \"false\"
      }
    }"
    ;;
  "rollout")
    kubectl patch configmap nextmcp-config --patch "{
      \"data\": {
        \"FEATURE_FLAG_${FEATURE_FLAG}_ROLLOUT\": \"${VALUE}\"
      }
    }"
    ;;
esac

# Signal pods to reload configuration
kubectl annotate pods -l app=nextmcp config-reload=$(date +%s)
```

## Canary Deployment

### Canary Deployment Strategy
```yaml
# k8s/canary-deployment.yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: nextmcp-canary
spec:
  replicas: 5
  strategy:
    canary:
      steps:
      - setWeight: 10
      - pause: {duration: 5m}
      - setWeight: 20
      - pause: {duration: 5m}
      - setWeight: 50
      - pause: {duration: 10m}
      - setWeight: 100
      canaryService: nextmcp-canary-service
      stableService: nextmcp-stable-service
      trafficRouting:
        nginx:
          stableIngress: nextmcp-stable
          additionalIngressAnnotations:
            canary-by-header: "x-canary"
      analysis:
        templates:
        - templateName: success-rate
        startingStep: 2
        args:
        - name: service-name
          value: nextmcp-canary-service
  selector:
    matchLabels:
      app: nextmcp
  template:
    metadata:
      labels:
        app: nextmcp
        version: canary
    spec:
      containers:
      - name: nextmcp
        image: nextmcp:canary
        ports:
        - containerPort: 3000
```

### Canary Analysis Template
```yaml
# k8s/analysis-template.yaml
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: success-rate
spec:
  args:
  - name: service-name
  metrics:
  - name: success-rate
    interval: 5m
    successCondition: result[0] >= 0.95
    provider:
      prometheus:
        address: http://prometheus:9090
        query: |
          sum(rate(http_requests_total{job="{{args.service-name}}", status!~"5.."}[5m])) /
          sum(rate(http_requests_total{job="{{args.service-name}}"}[5m]))
  - name: avg-response-time
    interval: 5m
    successCondition: result[0] <= 500
    provider:
      prometheus:
        address: http://prometheus:9090
        query: |
          histogram_quantile(0.95, 
            sum(rate(http_request_duration_seconds_bucket{job="{{args.service-name}}"}[5m])) by (le)
          ) * 1000
```

### Automated Canary Script
```bash
#!/bin/bash
# scripts/canary-deploy.sh

VERSION=$1
ROLLOUT_NAME="nextmcp-canary"

if [ -z "$VERSION" ]; then
  echo "Usage: $0 <version>"
  exit 1
fi

echo "Starting canary deployment for version $VERSION"

# 1. Update rollout with new image
kubectl argo rollouts set image $ROLLOUT_NAME nextmcp=nextmcp:$VERSION

# 2. Monitor rollout progress
kubectl argo rollouts get rollout $ROLLOUT_NAME --watch

# 3. Check if rollout was successful
ROLLOUT_STATUS=$(kubectl argo rollouts status $ROLLOUT_NAME --timeout 30m)

if [[ $ROLLOUT_STATUS == *"successfully rolled out"* ]]; then
  echo "Canary deployment successful for version $VERSION"
  
  # Update stable version tag
  docker tag nextmcp:$VERSION nextmcp:stable
  docker push nextmcp:stable
  
  # Clean up old versions (keep last 3)
  bash scripts/cleanup-old-versions.sh --keep=3
  
else
  echo "Canary deployment failed, rolling back..."
  kubectl argo rollouts abort $ROLLOUT_NAME
  kubectl argo rollouts undo $ROLLOUT_NAME
  exit 1
fi
```

## Rollback Procedures

### Automatic Rollback Configuration
```typescript
// config/rollback.config.ts
export interface RollbackConfig {
  triggerConditions: RollbackTrigger[];
  strategy: 'immediate' | 'gradual';
  retentionCount: number;
}

export const ROLLBACK_CONFIG: RollbackConfig = {
  triggerConditions: [
    {
      metric: 'error_rate',
      threshold: 0.05, // 5% error rate
      duration: '5m'
    },
    {
      metric: 'response_time_p95',
      threshold: 1000, // 1 second
      duration: '10m'
    },
    {
      metric: 'memory_usage',
      threshold: 0.9, // 90% memory usage
      duration: '5m'
    }
  ],
  strategy: 'immediate',
  retentionCount: 5
};
```

### Rollback Scripts
```bash
#!/bin/bash
# scripts/rollback.sh

DEPLOYMENT_NAME=${1:-nextmcp-app}
TARGET_VERSION=${2:-previous}

echo "Starting rollback for $DEPLOYMENT_NAME to $TARGET_VERSION"

# 1. Get current and previous versions
CURRENT_VERSION=$(kubectl get deployment $DEPLOYMENT_NAME -o jsonpath='{.spec.template.spec.containers[0].image}' | cut -d':' -f2)

if [ "$TARGET_VERSION" = "previous" ]; then
  # Get previous version from rollout history
  TARGET_VERSION=$(kubectl rollout history deployment/$DEPLOYMENT_NAME --revision=$(expr $(kubectl rollout history deployment/$DEPLOYMENT_NAME | tail -n 2 | head -n 1 | awk '{print $1}') - 1) | grep Image | awk '{print $2}' | cut -d':' -f2)
fi

echo "Rolling back from $CURRENT_VERSION to $TARGET_VERSION"

# 2. Perform rollback
kubectl rollout undo deployment/$DEPLOYMENT_NAME --to-revision=$(kubectl rollout history deployment/$DEPLOYMENT_NAME | grep $TARGET_VERSION | awk '{print $1}')

# 3. Wait for rollback to complete
kubectl rollout status deployment/$DEPLOYMENT_NAME --timeout=300s

if [ $? -eq 0 ]; then
  echo "Rollback completed successfully"
  
  # 4. Verify health
  bash scripts/health-check-deployment.sh
  
  # 5. Update feature flags if necessary
  if [ -f "config/rollback-feature-flags.yaml" ]; then
    kubectl apply -f config/rollback-feature-flags.yaml
  fi
  
  # 6. Notify stakeholders
  bash scripts/notify-rollback.sh --version="$TARGET_VERSION" --reason="Automatic rollback"
  
else
  echo "Rollback failed!"
  exit 1
fi
```

### Database Rollback Procedures
```bash
#!/bin/bash
# scripts/rollback-database.sh

TARGET_MIGRATION=$1

if [ -z "$TARGET_MIGRATION" ]; then
  echo "Usage: $0 <target-migration-version>"
  exit 1
fi

echo "Rolling back database to migration $TARGET_MIGRATION"

# 1. Create database backup before rollback
kubectl exec deployment/postgres -- pg_dump nextmcp > backup-pre-rollback-$(date +%Y%m%d-%H%M%S).sql

# 2. Run migration rollback
kubectl run migration-rollback --image=nextmcp:latest --rm -it --restart=Never \
  --command -- npm run migrate:down -- --to=$TARGET_MIGRATION

# 3. Verify database state
kubectl run migration-status --image=nextmcp:latest --rm -it --restart=Never \
  --command -- npm run migrate:status

echo "Database rollback completed"
```

## Production Readiness

### Pre-deployment Checklist
```bash
#!/bin/bash
# scripts/production-readiness-check.sh

echo "=== Production Readiness Checklist ==="

# 1. Security checks
echo "1. Running security checks..."
npm audit --audit-level moderate
docker run --rm -v $(pwd):/app clair-scanner nextmcp:latest

# 2. Performance tests
echo "2. Running performance tests..."
npm run test:performance
k6 run tests/load-test.js

# 3. Database migration validation
echo "3. Validating database migrations..."
npm run migrate:validate
npm run migrate:test

# 4. Configuration validation
echo "4. Validating configurations..."
npm run config:validate
bash scripts/validate-k8s-configs.sh

# 5. Dependency checks
echo "5. Checking dependencies..."
npm run deps:check
docker run --rm -v $(pwd):/app snyk/snyk:node test

# 6. Resource requirements
echo "6. Validating resource requirements..."
kubectl apply --dry-run=client -f k8s/
bash scripts/resource-calculator.sh

# 7. Monitoring and alerting setup
echo "7. Verifying monitoring setup..."
bash scripts/verify-monitoring.sh
bash scripts/verify-alerting.sh

# 8. Backup procedures
echo "8. Testing backup procedures..."
bash scripts/test-backup.sh

echo "Production readiness check completed"
```

### Health Check Implementation
```typescript
// health/health-check.service.ts
export class HealthCheckService {
  constructor(
    private mcpManager: MCPManager,
    private database: DatabaseService,
    private redis: RedisService
  ) {}
  
  async performHealthCheck(): Promise<HealthStatus> {
    const checks: HealthCheck[] = [];
    
    // Database connectivity
    checks.push(await this.checkDatabase());
    
    // Redis connectivity
    checks.push(await this.checkRedis());
    
    // MCP server connectivity
    checks.push(await this.checkMCPServers());
    
    // Memory usage
    checks.push(await this.checkMemoryUsage());
    
    // Disk space
    checks.push(await this.checkDiskSpace());
    
    const failedChecks = checks.filter(check => !check.healthy);
    
    return {
      healthy: failedChecks.length === 0,
      timestamp: new Date().toISOString(),
      checks: checks,
      version: process.env.APP_VERSION
    };
  }
  
  private async checkMCPServers(): Promise<HealthCheck> {
    try {
      const servers = await this.mcpManager.getAllServers();
      const unhealthyServers = servers.filter(s => !s.isHealthy);
      
      return {
        name: 'mcp-servers',
        healthy: unhealthyServers.length === 0,
        message: unhealthyServers.length > 0 
          ? `${unhealthyServers.length} servers unhealthy`
          : 'All servers healthy',
        details: {
          totalServers: servers.length,
          unhealthyServers: unhealthyServers.map(s => s.name)
        }
      };
    } catch (error) {
      return {
        name: 'mcp-servers',
        healthy: false,
        message: error.message
      };
    }
  }
}
```

### Deployment Validation
```bash
#!/bin/bash
# scripts/validate-deployment.sh

NAMESPACE=${1:-default}
DEPLOYMENT=${2:-nextmcp-app}

echo "Validating deployment $DEPLOYMENT in namespace $NAMESPACE"

# 1. Check deployment status
READY_REPLICAS=$(kubectl get deployment $DEPLOYMENT -n $NAMESPACE -o jsonpath='{.status.readyReplicas}')
DESIRED_REPLICAS=$(kubectl get deployment $DEPLOYMENT -n $NAMESPACE -o jsonpath='{.spec.replicas}')

if [ "$READY_REPLICAS" != "$DESIRED_REPLICAS" ]; then
  echo "ERROR: Only $READY_REPLICAS/$DESIRED_REPLICAS replicas ready"
  exit 1
fi

# 2. Check pod health
UNHEALTHY_PODS=$(kubectl get pods -n $NAMESPACE -l app=nextmcp --field-selector=status.phase!=Running --no-headers | wc -l)

if [ "$UNHEALTHY_PODS" -gt 0 ]; then
  echo "ERROR: $UNHEALTHY_PODS unhealthy pods found"
  kubectl get pods -n $NAMESPACE -l app=nextmcp --field-selector=status.phase!=Running
  exit 1
fi

# 3. Check service endpoints
ENDPOINTS=$(kubectl get endpoints -n $NAMESPACE nextmcp-service -o jsonpath='{.subsets[0].addresses[*].ip}' | wc -w)

if [ "$ENDPOINTS" -eq 0 ]; then
  echo "ERROR: No service endpoints available"
  exit 1
fi

# 4. Run application health check
for i in {1..5}; do
  HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://nextmcp-service.$NAMESPACE.svc.cluster.local:3000/health)
  if [ "$HTTP_STATUS" = "200" ]; then
    echo "Health check passed"
    break
  elif [ "$i" = 5 ]; then
    echo "ERROR: Health check failed after 5 attempts"
    exit 1
  fi
  sleep 10
done

echo "Deployment validation completed successfully"
```

This deployment guide provides comprehensive procedures for safely deploying NEXTMCP with phase-based rollout, feature flag management, canary deployment, and robust rollback capabilities.