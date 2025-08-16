# NextMCP LSPハイブリッドアーキテクチャ設計書

## 概要

NextMCPのLSPハイブリッドアーキテクチャは、Serena（セマンティック解析専門）とpython-lsp-specialist（構文解析・診断専門）を統合し、従来のMCP機能を超えた高度なコード解析・支援機能を提供します。サイドカーパターンによる疎結合設計により、各スペシャリストの独立性を保ちながら、統合された開発体験を実現します。

## LSPハイブリッドアーキテクチャ全体図

```mermaid
graph TB
    subgraph "Client Layer"
        CC[Claude Code]
        IDE[IDE/Editor]
        API[API Clients]
    end
    
    subgraph "NextMCP LSP Gateway"
        ROUTER[LSP Request Router]
        ORCHESTRATOR[Service Orchestrator]
        AGGREGATOR[Response Aggregator]
        CACHE[Analysis Cache]
    end
    
    subgraph "Serena Specialist Sidecar"
        SERENA[Serena Core Engine]
        SEMANTIC[Semantic Analysis]
        PROJECT[Project Structure Analysis]
        MEMORY[Context Memory]
    end
    
    subgraph "Python LSP Specialist Sidecar"
        PYLSP[Python LSP Core]
        SYNTAX[Syntax Analysis]
        DIAGNOSTICS[Diagnostics Engine]
        COMPLETION[Code Completion]
    end
    
    subgraph "Shared Infrastructure"
        CONFIG[Configuration Store]
        SYNC[State Synchronization]
        METRICS[Metrics Collection]
        EVENTS[Event Bus]
    end
    
    subgraph "Legacy MCP Servers"
        FS[Filesystem MCP]
        MEM_MCP[Memory Bank MCP]
        KB[Knowledge Graph MCP]
    end
    
    CC --> ROUTER
    IDE --> ROUTER
    API --> ROUTER
    
    ROUTER --> ORCHESTRATOR
    ORCHESTRATOR --> SERENA
    ORCHESTRATOR --> PYLSP
    ORCHESTRATOR --> AGGREGATOR
    
    SERENA --> SEMANTIC
    SERENA --> PROJECT
    SERENA --> MEMORY
    
    PYLSP --> SYNTAX
    PYLSP --> DIAGNOSTICS
    PYLSP --> COMPLETION
    
    SERENA --> SYNC
    PYLSP --> SYNC
    SYNC --> CONFIG
    
    ORCHESTRATOR --> CACHE
    CACHE --> FS
    MEMORY --> MEM_MCP
    PROJECT --> KB
    
    SERENA --> EVENTS
    PYLSP --> EVENTS
    EVENTS --> METRICS
```

## サイドカーパターン実装

### Sidecar Container 設計

```yaml
# docker-compose.yml
version: '3.8'
services:
  nextmcp-gateway:
    image: nextmcp/lsp-gateway:latest
    ports:
      - "8080:8080"
    environment:
      - SERENA_SIDECAR_URL=http://serena-sidecar:8081
      - PYLSP_SIDECAR_URL=http://pylsp-sidecar:8082
    depends_on:
      - serena-sidecar
      - pylsp-sidecar
      - redis
    volumes:
      - ./config:/app/config
      - ./workspace:/workspace:ro
  
  serena-sidecar:
    image: nextmcp/serena-specialist:latest
    ports:
      - "8081:8081"
    environment:
      - REDIS_URL=redis://redis:6379
      - WORKSPACE_PATH=/workspace
      - LOG_LEVEL=info
    volumes:
      - ./workspace:/workspace:ro
      - serena-cache:/app/cache
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
  
  pylsp-sidecar:
    image: nextmcp/pylsp-specialist:latest
    ports:
      - "8082:8082"
    environment:
      - REDIS_URL=redis://redis:6379
      - WORKSPACE_PATH=/workspace
      - PYTHON_PATH=/usr/local/lib/python3.11
    volumes:
      - ./workspace:/workspace:ro
      - pylsp-cache:/app/cache
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '0.5'
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data

volumes:
  serena-cache:
  pylsp-cache:
  redis-data:
```

### Sidecar間通信プロトコル

```typescript
// LSP Sidecar間通信プロトコル
interface SidecarCommunicationProtocol {
  // 標準LSPリクエスト/レスポンス
  sendLSPRequest<T>(sidecar: SidecarType, request: LSPRequest): Promise<LSPResponse<T>>;
  
  // 並列分析リクエスト
  sendParallelAnalysis(requests: ParallelAnalysisRequest[]): Promise<AggregatedResponse>;
  
  // 状態同期
  synchronizeState(state: SharedState): Promise<void>;
  
  // イベント通知
  publishEvent(event: SidecarEvent): Promise<void>;
  subscribeToEvents(eventTypes: string[], handler: EventHandler): void;
}

type SidecarType = 'serena' | 'pylsp' | 'future-specialist';

interface LSPRequest {
  id: string;
  method: string;
  params: any;
  metadata: RequestMetadata;
}

interface LSPResponse<T> {
  id: string;
  result?: T;
  error?: LSPError;
  metadata: ResponseMetadata;
}

interface RequestMetadata {
  timestamp: number;
  source: string;
  priority: 'low' | 'normal' | 'high' | 'urgent';
  timeout: number;
  correlation_id?: string;
}
```

### Serena Specialist Sidecar実装

```typescript
class SerenaSpecialistSidecar {
  private analysisCache: AnalysisCache;
  private semanticEngine: SemanticAnalysisEngine;
  private projectAnalyzer: ProjectStructureAnalyzer;
  private contextMemory: ContextMemoryManager;
  
  constructor(config: SerenaConfig) {
    this.analysisCache = new AnalysisCache(config.cache);
    this.semanticEngine = new SemanticAnalysisEngine(config.semantic);
    this.projectAnalyzer = new ProjectStructureAnalyzer(config.project);
    this.contextMemory = new ContextMemoryManager(config.memory);
  }
  
  // セマンティック解析エンドポイント
  async handleSemanticAnalysis(request: SemanticAnalysisRequest): Promise<SemanticAnalysisResponse> {
    const { fileUri, analysisType, depth } = request.params;
    
    // キャッシュ確認
    const cached = await this.analysisCache.get(fileUri, analysisType);
    if (cached && !this.isStale(cached)) {
      return cached;
    }
    
    // 新規解析実行
    const result = await this.performSemanticAnalysis(fileUri, analysisType, depth);
    
    // キャッシュ更新
    await this.analysisCache.set(fileUri, analysisType, result);
    
    return result;
  }
  
  private async performSemanticAnalysis(
    fileUri: string, 
    analysisType: SemanticAnalysisType, 
    depth: AnalysisDepth
  ): Promise<SemanticAnalysisResponse> {
    
    switch (analysisType) {
      case 'symbol_relationships':
        return await this.analyzeSymbolRelationships(fileUri, depth);
      
      case 'dependency_graph':
        return await this.analyzeDependencyGraph(fileUri, depth);
      
      case 'code_patterns':
        return await this.analyzeCodePatterns(fileUri, depth);
      
      case 'architectural_insights':
        return await this.analyzeArchitecturalInsights(fileUri, depth);
      
      default:
        throw new Error(`Unsupported analysis type: ${analysisType}`);
    }
  }
  
  // プロジェクト構造解析
  async handleProjectAnalysis(request: ProjectAnalysisRequest): Promise<ProjectAnalysisResponse> {
    const { projectPath, scope, includePatterns, excludePatterns } = request.params;
    
    const analysisResult = await this.projectAnalyzer.analyze({
      path: projectPath,
      scope,
      include: includePatterns,
      exclude: excludePatterns,
      enableCaching: true
    });
    
    // 結果をKnowledge Graphに保存
    await this.contextMemory.storeProjectStructure(projectPath, analysisResult);
    
    return {
      structure: analysisResult.structure,
      metrics: analysisResult.metrics,
      insights: analysisResult.insights,
      recommendations: this.generateRecommendations(analysisResult)
    };
  }
  
  // コンテキスト記憶管理
  async handleContextMemory(request: ContextMemoryRequest): Promise<ContextMemoryResponse> {
    const { operation, data } = request.params;
    
    switch (operation) {
      case 'store':
        await this.contextMemory.store(data.key, data.value, data.metadata);
        break;
      
      case 'retrieve':
        const result = await this.contextMemory.retrieve(data.key, data.filters);
        return { result };
      
      case 'search':
        const searchResults = await this.contextMemory.search(data.query, data.options);
        return { results: searchResults };
      
      case 'invalidate':
        await this.contextMemory.invalidate(data.pattern);
        break;
    }
    
    return { success: true };
  }
}
```

### Python LSP Specialist Sidecar実装

```typescript
class PythonLSPSpecialistSidecar {
  private lspClient: PythonLSPClient;
  private diagnosticsEngine: DiagnosticsEngine;
  private completionEngine: CompletionEngine;
  private formattingEngine: FormattingEngine;
  
  constructor(config: PythonLSPConfig) {
    this.lspClient = new PythonLSPClient(config.lsp);
    this.diagnosticsEngine = new DiagnosticsEngine(config.diagnostics);
    this.completionEngine = new CompletionEngine(config.completion);
    this.formattingEngine = new FormattingEngine(config.formatting);
  }
  
  // 診断情報提供
  async handleDiagnostics(request: DiagnosticsRequest): Promise<DiagnosticsResponse> {
    const { fileUri, includeTypes } = request.params;
    
    // Python LSPサーバーから診断情報取得
    const lspDiagnostics = await this.lspClient.getDiagnostics(fileUri);
    
    // 追加の静的解析実行
    const staticAnalysis = await this.diagnosticsEngine.analyzeFile(fileUri, {
      includeComplexity: includeTypes.includes('complexity'),
      includeStyleIssues: includeTypes.includes('style'),
      includeSecurityIssues: includeTypes.includes('security'),
      includePerformanceIssues: includeTypes.includes('performance')
    });
    
    // 結果統合
    const combinedDiagnostics = this.mergeDiagnostics(lspDiagnostics, staticAnalysis);
    
    return {
      diagnostics: combinedDiagnostics,
      summary: this.generateDiagnosticsSummary(combinedDiagnostics),
      recommendations: this.generateFixRecommendations(combinedDiagnostics)
    };
  }
  
  // コード補完
  async handleCompletion(request: CompletionRequest): Promise<CompletionResponse> {
    const { fileUri, position, context } = request.params;
    
    // 基本的なLSP補完
    const lspCompletions = await this.lspClient.getCompletions(fileUri, position);
    
    // コンテキスト対応拡張補完
    const enhancedCompletions = await this.completionEngine.enhanceCompletions(
      lspCompletions,
      {
        context,
        projectScope: await this.getProjectScope(fileUri),
        semanticHints: await this.getSemanticHints(fileUri, position)
      }
    );
    
    return {
      completions: enhancedCompletions,
      contextInfo: context,
      performance: {
        lspTime: this.lspClient.lastRequestTime,
        enhancementTime: this.completionEngine.lastEnhancementTime
      }
    };
  }
  
  // フォーマッティング
  async handleFormatting(request: FormattingRequest): Promise<FormattingResponse> {
    const { fileUri, options } = request.params;
    
    // 複数フォーマッタの並列実行
    const formattingResults = await Promise.all([
      this.formattingEngine.formatWithBlack(fileUri, options),
      this.formattingEngine.formatWithIsort(fileUri, options),
      this.formattingEngine.formatWithAutopep8(fileUri, options)
    ]);
    
    // 最適な結果の選択と統合
    const bestResult = this.selectBestFormattingResult(formattingResults);
    
    return {
      edits: bestResult.edits,
      formatterUsed: bestResult.formatter,
      diagnosticsImproved: await this.validateFormattingImprovement(fileUri, bestResult.edits)
    };
  }
}
```

## 通信プロトコル設計

### HTTP/WebSocket ハイブリッド通信

```typescript
interface LSPGatewayProtocol {
  // HTTP リクエスト（短期実行）
  httpEndpoints: {
    '/lsp/semantic/analyze': 'POST';
    '/lsp/python/diagnostics': 'POST';
    '/lsp/python/format': 'POST';
    '/lsp/completion': 'POST';
    '/lsp/health': 'GET';
  };
  
  // WebSocket（長期実行・リアルタイム）
  websocketEvents: {
    'project.analysis.start': ProjectAnalysisStartEvent;
    'project.analysis.progress': ProjectAnalysisProgressEvent;
    'project.analysis.complete': ProjectAnalysisCompleteEvent;
    'semantic.cache.invalidated': CacheInvalidationEvent;
    'diagnostics.updated': DiagnosticsUpdateEvent;
  };
}

class LSPGatewayServer {
  private express: Express;
  private socketIO: Server;
  private sidecarClients: Map<SidecarType, SidecarClient>;
  
  constructor(config: GatewayConfig) {
    this.express = express();
    this.socketIO = new Server(this.express);
    this.sidecarClients = new Map();
    
    this.setupHTTPEndpoints();
    this.setupWebSocketHandlers();
    this.initializeSidecarClients(config.sidecars);
  }
  
  private setupHTTPEndpoints(): void {
    // セマンティック解析エンドポイント
    this.express.post('/lsp/semantic/analyze', async (req, res) => {
      try {
        const request = this.validateSemanticRequest(req.body);
        const serenaClient = this.sidecarClients.get('serena');
        
        const result = await serenaClient.sendRequest('semantic.analyze', request);
        
        res.json({
          success: true,
          data: result,
          metadata: {
            timestamp: Date.now(),
            sidecarVersion: serenaClient.version,
            cacheHit: result.metadata?.cacheHit || false
          }
        });
      } catch (error) {
        this.handleError(error, res);
      }
    });
    
    // Python診断エンドポイント
    this.express.post('/lsp/python/diagnostics', async (req, res) => {
      try {
        const request = this.validateDiagnosticsRequest(req.body);
        const pylspClient = this.sidecarClients.get('pylsp');
        
        const result = await pylspClient.sendRequest('python.diagnostics', request);
        
        res.json({
          success: true,
          data: result,
          metadata: {
            timestamp: Date.now(),
            sidecarVersion: pylspClient.version,
            diagnosticsCount: result.diagnostics?.length || 0
          }
        });
      } catch (error) {
        this.handleError(error, res);
      }
    });
  }
  
  private setupWebSocketHandlers(): void {
    this.socketIO.on('connection', (socket) => {
      // プロジェクト解析開始
      socket.on('project.analyze', async (data) => {
        try {
          const sessionId = this.generateSessionId();
          
          // 解析開始通知
          socket.emit('project.analysis.start', { sessionId, timestamp: Date.now() });
          
          // Serenaサイドカーで解析実行
          const serenaClient = this.sidecarClients.get('serena');
          const analysisStream = serenaClient.startProjectAnalysis(data.projectPath, {
            onProgress: (progress) => {
              socket.emit('project.analysis.progress', { sessionId, ...progress });
            }
          });
          
          const result = await analysisStream;
          
          // 解析完了通知
          socket.emit('project.analysis.complete', { sessionId, result, timestamp: Date.now() });
          
        } catch (error) {
          socket.emit('project.analysis.error', { error: error.message, timestamp: Date.now() });
        }
      });
      
      // リアルタイム診断要求
      socket.on('diagnostics.watch', async (data) => {
        const { fileUri, options } = data;
        
        // ファイル変更監視開始
        const watcher = this.startFileWatcher(fileUri, async (change) => {
          const pylspClient = this.sidecarClients.get('pylsp');
          const diagnostics = await pylspClient.sendRequest('python.diagnostics', {
            fileUri: change.uri,
            includeTypes: options.includeTypes
          });
          
          socket.emit('diagnostics.updated', {
            fileUri: change.uri,
            diagnostics: diagnostics.diagnostics,
            timestamp: Date.now()
          });
        });
        
        // 接続終了時にウォッチャーを停止
        socket.on('disconnect', () => {
          watcher.stop();
        });
      });
    });
  }
}
```

### gRPC サイドカー間通信

```protobuf
// lsp_sidecar.proto
syntax = "proto3";

package nextmcp.lsp;

// Serena Specialist Service
service SerenaSpecialist {
  rpc AnalyzeSemantics(SemanticAnalysisRequest) returns (SemanticAnalysisResponse);
  rpc AnalyzeProject(ProjectAnalysisRequest) returns (stream ProjectAnalysisEvent);
  rpc ManageContext(ContextMemoryRequest) returns (ContextMemoryResponse);
  rpc GetSymbolRelationships(SymbolRequest) returns (SymbolRelationshipsResponse);
}

// Python LSP Specialist Service
service PythonLSPSpecialist {
  rpc GetDiagnostics(DiagnosticsRequest) returns (DiagnosticsResponse);
  rpc GetCompletions(CompletionRequest) returns (CompletionResponse);
  rpc FormatCode(FormattingRequest) returns (FormattingResponse);
  rpc AnalyzeComplexity(ComplexityRequest) returns (ComplexityResponse);
}

// 共通メッセージ定義
message SemanticAnalysisRequest {
  string file_uri = 1;
  string analysis_type = 2;
  int32 depth = 3;
  map<string, string> options = 4;
}

message SemanticAnalysisResponse {
  repeated SymbolInfo symbols = 1;
  repeated Relationship relationships = 2;
  repeated Insight insights = 3;
  AnalysisMetadata metadata = 4;
}

message DiagnosticsRequest {
  string file_uri = 1;
  repeated string include_types = 2;
  DiagnosticsOptions options = 3;
}

message DiagnosticsResponse {
  repeated Diagnostic diagnostics = 1;
  DiagnosticsSummary summary = 2;
  repeated Recommendation recommendations = 3;
}
```

## 状態管理とデータ同期

### 分散状態管理

```typescript
class DistributedStateManager {
  private redisClient: Redis;
  private eventBus: EventBus;
  private stateVersions: Map<string, number>;
  
  constructor(redisConfig: RedisConfig) {
    this.redisClient = new Redis(redisConfig);
    this.eventBus = new EventBus();
    this.stateVersions = new Map();
  }
  
  // 状態同期
  async synchronizeState(key: string, state: any, version: number): Promise<void> {
    const currentVersion = this.stateVersions.get(key) || 0;
    
    if (version <= currentVersion) {
      throw new ConflictError(`State version conflict for key: ${key}`);
    }
    
    // Redisに状態保存
    await this.redisClient.hset(`state:${key}`, {
      data: JSON.stringify(state),
      version: version.toString(),
      timestamp: Date.now().toString()
    });
    
    // バージョン更新
    this.stateVersions.set(key, version);
    
    // 他のサイドカーに変更通知
    await this.eventBus.publish('state.changed', {
      key,
      version,
      timestamp: Date.now()
    });
  }
  
  // 状態取得
  async getState<T>(key: string): Promise<StateWithMetadata<T> | null> {
    const result = await this.redisClient.hmget(`state:${key}`, 'data', 'version', 'timestamp');
    
    if (!result[0]) {
      return null;
    }
    
    return {
      data: JSON.parse(result[0]),
      version: parseInt(result[1]),
      timestamp: parseInt(result[2])
    };
  }
  
  // 状態変更監視
  subscribeToStateChanges(pattern: string, handler: StateChangeHandler): void {
    this.eventBus.subscribe('state.changed', (event) => {
      if (event.key.match(pattern)) {
        handler(event);
      }
    });
  }
}
```

### キャッシュ階層化戦略

```typescript
class HierarchicalCache {
  private memoryCache: Map<string, CacheEntry>;
  private redisCache: Redis;
  private diskCache: DiskCache;
  
  constructor(config: CacheConfig) {
    this.memoryCache = new Map();
    this.redisCache = new Redis(config.redis);
    this.diskCache = new DiskCache(config.disk);
  }
  
  async get<T>(key: string): Promise<T | null> {
    // 1. メモリキャッシュ確認
    const memoryEntry = this.memoryCache.get(key);
    if (memoryEntry && !this.isExpired(memoryEntry)) {
      return memoryEntry.data;
    }
    
    // 2. Redisキャッシュ確認
    const redisData = await this.redisCache.get(key);
    if (redisData) {
      const parsed = JSON.parse(redisData);
      if (!this.isExpired(parsed)) {
        // メモリキャッシュに昇格
        this.memoryCache.set(key, parsed);
        return parsed.data;
      }
    }
    
    // 3. ディスクキャッシュ確認
    const diskData = await this.diskCache.get(key);
    if (diskData && !this.isExpired(diskData)) {
      // 上位キャッシュに昇格
      await this.redisCache.setex(key, diskData.ttl, JSON.stringify(diskData));
      this.memoryCache.set(key, diskData);
      return diskData.data;
    }
    
    return null;
  }
  
  async set<T>(key: string, data: T, ttl: number): Promise<void> {
    const entry: CacheEntry = {
      data,
      timestamp: Date.now(),
      ttl
    };
    
    // すべての階層に保存
    this.memoryCache.set(key, entry);
    await this.redisCache.setex(key, ttl, JSON.stringify(entry));
    await this.diskCache.set(key, entry);
  }
  
  // キャッシュ無効化（全階層）
  async invalidate(pattern: string): Promise<void> {
    // メモリキャッシュから削除
    for (const key of this.memoryCache.keys()) {
      if (key.match(pattern)) {
        this.memoryCache.delete(key);
      }
    }
    
    // Redisキャッシュから削除
    const redisKeys = await this.redisCache.keys(pattern);
    if (redisKeys.length > 0) {
      await this.redisCache.del(...redisKeys);
    }
    
    // ディスクキャッシュから削除
    await this.diskCache.invalidatePattern(pattern);
  }
}
```

## パフォーマンス最適化

### 並列処理とリクエスト最適化

```typescript
class LSPRequestOptimizer {
  private requestQueue: PriorityQueue<LSPRequest>;
  private batchProcessor: BatchProcessor;
  private circuitBreaker: CircuitBreaker;
  
  constructor(config: OptimizerConfig) {
    this.requestQueue = new PriorityQueue();
    this.batchProcessor = new BatchProcessor(config.batch);
    this.circuitBreaker = new CircuitBreaker(config.circuitBreaker);
  }
  
  // 並列分析リクエスト最適化
  async optimizeParallelAnalysis(requests: AnalysisRequest[]): Promise<AnalysisResponse[]> {
    // 1. リクエストを種類別に分類
    const categorizedRequests = this.categorizeRequests(requests);
    
    // 2. サイドカー別に並列実行
    const parallelPromises = Object.entries(categorizedRequests).map(
      async ([sidecarType, sidecarRequests]) => {
        if (sidecarRequests.length === 0) return [];
        
        return await this.circuitBreaker.execute(async () => {
          const sidecar = this.getSidecar(sidecarType as SidecarType);
          
          // バッチ処理可能な場合はバッチで実行
          if (this.batchProcessor.canBatch(sidecarRequests)) {
            return await sidecar.sendBatchRequest(sidecarRequests);
          } else {
            // 個別並列実行
            return await Promise.all(
              sidecarRequests.map(req => sidecar.sendRequest(req.method, req.params))
            );
          }
        });
      }
    );
    
    // 3. 結果を統合
    const results = await Promise.all(parallelPromises);
    return this.aggregateResults(results.flat());
  }
  
  // リクエスト優先度管理
  private categorizeRequests(requests: AnalysisRequest[]): Record<string, AnalysisRequest[]> {
    const categories: Record<string, AnalysisRequest[]> = {
      serena: [],
      pylsp: []
    };
    
    for (const request of requests) {
      // リクエストタイプに基づいてサイドカーを決定
      if (this.isSemanticRequest(request)) {
        categories.serena.push(request);
      } else if (this.isPythonLSPRequest(request)) {
        categories.pylsp.push(request);
      }
    }
    
    return categories;
  }
  
  // サーキットブレーカーパターン
  private setupCircuitBreaker(): void {
    this.circuitBreaker.onStateChange((state) => {
      switch (state) {
        case 'OPEN':
          logger.warn('Circuit breaker opened - falling back to cached responses');
          break;
        case 'HALF_OPEN':
          logger.info('Circuit breaker half-open - testing recovery');
          break;
        case 'CLOSED':
          logger.info('Circuit breaker closed - normal operation resumed');
          break;
      }
    });
  }
}
```

### 適応的キャッシュ戦略

```typescript
class AdaptiveCacheManager {
  private accessPatterns: Map<string, AccessPattern>;
  private cacheMetrics: CacheMetrics;
  
  constructor() {
    this.accessPatterns = new Map();
    this.cacheMetrics = new CacheMetrics();
    
    // 定期的にキャッシュ戦略を最適化
    setInterval(() => this.optimizeCacheStrategy(), 300000); // 5分間隔
  }
  
  // アクセスパターンに基づく適応的TTL
  calculateAdaptiveTTL(key: string, contentType: string): number {
    const pattern = this.accessPatterns.get(key);
    const baselineTTL = this.getBaselineTTL(contentType);
    
    if (!pattern) {
      return baselineTTL;
    }
    
    // アクセス頻度に基づくTTL調整
    const frequencyMultiplier = Math.min(2.0, Math.max(0.1, pattern.accessFrequency / 10));
    
    // 最終アクセスからの経過時間による調整
    const timeSinceLastAccess = Date.now() - pattern.lastAccess;
    const recencyMultiplier = Math.max(0.5, Math.min(2.0, 86400000 / timeSinceLastAccess)); // 24時間基準
    
    // ファイル変更頻度による調整
    const stabilityMultiplier = Math.max(0.2, Math.min(3.0, 1 / (pattern.changeFrequency + 0.1)));
    
    return Math.round(baselineTTL * frequencyMultiplier * recencyMultiplier * stabilityMultiplier);
  }
  
  // プリロード戦略
  async preloadPredictiveCache(projectPath: string): Promise<void> {
    // プロジェクト構造の事前解析
    const projectStructure = await this.analyzeProjectStructure(projectPath);
    
    // 重要ファイルの特定
    const criticalFiles = this.identifyCriticalFiles(projectStructure);
    
    // 並列プリロード実行
    await Promise.all(
      criticalFiles.map(async (file) => {
        try {
          // セマンティック解析のプリロード
          await this.preloadSemanticAnalysis(file.path);
          
          // 診断情報のプリロード（Pythonファイルの場合）
          if (file.type === 'python') {
            await this.preloadDiagnostics(file.path);
          }
        } catch (error) {
          // プリロードエラーは記録するが処理は続行
          logger.warn(`Preload failed for ${file.path}:`, error);
        }
      })
    );
  }
  
  private optimizeCacheStrategy(): void {
    const metrics = this.cacheMetrics.getMetrics();
    
    // キャッシュヒット率が低い場合の調整
    if (metrics.hitRate < 0.7) {
      this.increaseCacheSizes();
      this.extendTTLs();
    }
    
    // メモリ使用量が高い場合の調整
    if (metrics.memoryUsage > 0.8) {
      this.implementLRUEviction();
      this.reducePreloadScope();
    }
    
    // アクセスパターンに基づく最適化
    this.optimizeBasedOnAccessPatterns();
  }
}
```

## エラーハンドリングと復旧

### 障害隔離とフォールバック戦略

```typescript
class LSPFaultTolerance {
  private healthCheckers: Map<SidecarType, HealthChecker>;
  private fallbackStrategies: Map<string, FallbackStrategy>;
  
  constructor() {
    this.healthCheckers = new Map();
    this.fallbackStrategies = new Map();
    
    this.initializeFallbackStrategies();
    this.startHealthMonitoring();
  }
  
  private initializeFallbackStrategies(): void {
    // Serena障害時のフォールバック
    this.fallbackStrategies.set('serena.semantic_analysis', {
      fallbackMethod: 'basic_ast_analysis',
      graceDegradation: true,
      cacheOnlyMode: true
    });
    
    // Python LSP障害時のフォールバック
    this.fallbackStrategies.set('pylsp.diagnostics', {
      fallbackMethod: 'static_analysis_only',
      graceDegradation: true,
      offlineMode: true
    });
    
    // 完全障害時のフォールバック
    this.fallbackStrategies.set('complete_failure', {
      fallbackMethod: 'legacy_mcp_only',
      graceDegradation: false,
      emergencyMode: true
    });
  }
  
  async handleSidecarFailure(sidecar: SidecarType, error: Error): Promise<void> {
    logger.error(`Sidecar ${sidecar} failed:`, error);
    
    // 1. ヘルスチェッカーにマーク
    const healthChecker = this.healthCheckers.get(sidecar);
    healthChecker?.markUnhealthy(error);
    
    // 2. 適切なフォールバック戦略を選択
    const strategy = this.selectFallbackStrategy(sidecar, error);
    
    // 3. フォールバックモードに切り替え
    await this.activateFallbackMode(sidecar, strategy);
    
    // 4. 自動復旧を試行
    this.scheduleRecoveryAttempt(sidecar);
    
    // 5. アラート送信
    await this.sendFailureAlert(sidecar, error);
  }
  
  private selectFallbackStrategy(sidecar: SidecarType, error: Error): FallbackStrategy {
    // エラーの種類に基づいて戦略を選択
    if (error instanceof NetworkError) {
      return this.fallbackStrategies.get(`${sidecar}.network_failure`);
    } else if (error instanceof TimeoutError) {
      return this.fallbackStrategies.get(`${sidecar}.timeout`);
    } else if (error instanceof OutOfMemoryError) {
      return this.fallbackStrategies.get(`${sidecar}.memory_exhausted`);
    } else {
      return this.fallbackStrategies.get(`${sidecar}.general_failure`);
    }
  }
  
  private async activateFallbackMode(sidecar: SidecarType, strategy: FallbackStrategy): Promise<void> {
    switch (strategy.fallbackMethod) {
      case 'basic_ast_analysis':
        await this.activateBasicASTAnalysis();
        break;
      case 'static_analysis_only':
        await this.activateStaticAnalysisOnly();
        break;
      case 'cache_only_mode':
        await this.activateCacheOnlyMode(sidecar);
        break;
      case 'legacy_mcp_only':
        await this.activateLegacyMCPOnly();
        break;
    }
  }
}
```

## 実装フェーズ計画

### Phase 1: Foundation (Week 1-2)
- [ ] LSP Gateway基本実装
- [ ] Sidecar間通信プロトコル
- [ ] 基本状態管理システム
- [ ] ヘルスチェック機能

### Phase 2: Serena Integration (Week 3-4)
- [ ] Serena Specialist Sidecar実装
- [ ] セマンティック解析API
- [ ] プロジェクト構造解析
- [ ] Context Memory統合

### Phase 3: Python LSP Integration (Week 5-6)
- [ ] Python LSP Specialist Sidecar実装
- [ ] 診断・補完・フォーマット機能
- [ ] 静的解析強化
- [ ] パフォーマンス最適化

### Phase 4: Production Ready (Week 7-8)
- [ ] 障害耐性システム完成
- [ ] 包括的監視・ログシステム
- [ ] 適応的キャッシュシステム
- [ ] ロードテスト・チューニング

---

**更新履歴**
- 2025-01-15: 初版作成
- 次回更新予定: Phase 1実装開始後の設計調整