# Developer Implementation Guide

## 🚨 CRITICAL: Serena-Exclusive Implementation Rules

### ⚠️ ZERO TOLERANCE ENFORCEMENT
All implementation in the NEXTMCP project MUST follow these critical rules:

1. **TDD厳守**: Strict Test-Driven Development - NO implementation without tests first
2. **Serena専用実装**: ALL code changes through Serena subagent/MCP ONLY
3. **Edit Commands FORBIDDEN**: Claude Code Edit/MultiEdit/Write commands are STRICTLY PROHIBITED
4. **Quality Gate Compliance**: Mandatory [QG] audits before phase completion
5. **Session Management**: Mandatory breaks between phases with handover documentation

### 🛠️ ALLOWED vs FORBIDDEN Tools

#### ✅ ALLOWED (Serena-Exclusive)
```bash
# Serena Subagent Commands
[serena] analyze <target>          # Code analysis
[serena] implement <feature>       # Feature implementation  
[serena] refactor <code>          # Code refactoring
[serena] test <component>         # Test creation/execution
[serena] review <changes>         # Code review

# Quality Gate Integration
[QG] audit                        # Quality audit
[QG] compliance                   # Compliance check
[QG] phase status                 # Phase status

# Documentation (for handover.md only)
Handover documentation updates
Session management documentation
```

#### ❌ FORBIDDEN (Zero Tolerance)
```bash
# Claude Code File Operations (BANNED)
Edit <file>                       # File editing
MultiEdit <file>                  # Multiple file editing  
Write <file>                      # File writing
Read <file>                       # File reading for implementation

# Other MCP Tools for Implementation (BANNED)
mcp__filesystem__*                # Filesystem operations
mcp__memory-integration__*        # Memory operations
Any direct file manipulation      # Direct file access
```

### 🔄 Mandatory TDD Workflow
```python
# REQUIRED TDD Cycle (via Serena ONLY)
def implement_feature_tdd():
    # RED Phase: Write failing tests FIRST
    tests = serena.create_tests(feature_spec)
    assert tests.fail(), "Tests must fail initially"
    
    # GREEN Phase: Minimal implementation
    implementation = serena.implement_minimal(feature_spec)
    assert tests.pass_with(implementation), "Tests must pass"
    
    # REFACTOR Phase: Design improvement
    refactored = serena.refactor_for_quality(implementation)
    assert tests.still_pass(refactored), "Tests must remain passing"
    assert meets_design_standards(refactored), "Must meet quality standards"
    
    return refactored
```

---

## Overview
This guide provides step-by-step procedures for implementing NEXTMCP features following specification-driven development principles with STRICT enforcement of Serena-exclusive implementation.

## Table of Contents
1. [Environment Setup](#environment-setup)
2. [Development Workflow](#development-workflow)
3. [Code Standards](#code-standards)
4. [Testing Protocols](#testing-protocols)
5. [Git Workflow](#git-workflow)
6. [Feature Implementation](#feature-implementation)

## Environment Setup

### Prerequisites
```bash
# Required versions
node.js >= 18.0.0
npm >= 9.0.0
python >= 3.9
docker >= 20.10
```

### Initial Setup
```bash
# 1. Clone and setup project
git clone <repository-url> nextmcp
cd nextmcp

# 2. Install dependencies
npm install
pip install -r requirements.txt

# 3. Setup environment variables
cp .env.example .env
# Edit .env with your configurations

# 4. Initialize database
npm run db:init
npm run db:migrate

# 5. Setup development containers
docker-compose -f docker-compose.dev.yml up -d

# 6. Verify setup
npm run health-check
```

### IDE Configuration
```json
// .vscode/settings.json
{
  "typescript.preferences.importModuleSpecifier": "relative",
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
  "files.associations": {
    "*.mcp": "json"
  }
}
```

## Development Workflow

### 1. Feature Development Process (SERENA-EXCLUSIVE TDD)

#### ⚠️ CRITICAL: Serena-Only Implementation Workflow
```bash
# Step 1: Create feature branch (standard git)
git checkout -b feature/mcp-server-integration

# Step 2: TDD RED Phase - Write tests FIRST (via Serena ONLY)
[serena] analyze feature/requirements
[serena] test create failing_tests_for_feature
assert tests.fail(), "Tests must fail initially (RED phase)"

# Step 3: TDD GREEN Phase - Minimal implementation (via Serena ONLY)  
[serena] implement minimal_feature_implementation
assert tests.pass(), "Tests must pass with minimal implementation"

# Step 4: TDD REFACTOR Phase - Quality improvement (via Serena ONLY)
[serena] refactor improve_design_and_quality
assert tests.still_pass(), "Tests must remain passing after refactor"

# Step 5: Quality gate validation
[QG] audit feature_implementation
assert quality_gate.passes(), "Quality gate must pass before merge"

# FORBIDDEN COMMANDS (will cause immediate session termination):
# Edit <file>                    # BANNED
# MultiEdit <file>              # BANNED  
# Write <file>                  # BANNED
# npm run generate:*            # Use [serena] instead
```

#### 🛡️ Implementation Enforcement Checks
```python
# Automatic enforcement during development
class SerenaExclusiveEnforcer:
    def check_implementation_attempt(self, command):
        forbidden_commands = [
            'Edit', 'MultiEdit', 'Write', 'Read',
            'mcp__filesystem__*', 'npm run generate'
        ]
        
        if any(cmd in command for cmd in forbidden_commands):
            raise CriticalViolation(f"FORBIDDEN COMMAND: {command}")
            terminate_session_immediately()
            
        if not command.startswith('[serena]'):
            if self.is_implementation_command(command):
                raise CriticalViolation("All implementation must use [serena]")
                
        return self.validate_tdd_compliance(command)
```

### 2. Code Generation Templates
```bash
# Generate MCP server template
npm run generate:mcp-server -- --name=CustomServer --type=data

# Generate protocol handler
npm run generate:protocol -- --name=JSONRPCHandler

# Generate middleware
npm run generate:middleware -- --name=AuthenticationMiddleware
```

### 3. Hot Reload Development
```bash
# Start development server with hot reload
npm run dev

# Start with specific MCP server
npm run dev -- --mcp-server=filesystem

# Start with debug mode
npm run dev:debug
```

## Code Standards

### TypeScript Standards
```typescript
// interfaces/mcp-server.interface.ts
export interface MCPServerConfig {
  readonly name: string;
  readonly version: string;
  readonly capabilities: ServerCapabilities;
  readonly transport: TransportConfig;
}

// Use strict typing
export class MCPServerManager implements IMCPServerManager {
  private readonly servers: Map<string, MCPServer> = new Map();
  
  constructor(
    private readonly config: MCPServerConfig,
    private readonly logger: ILogger
  ) {}
  
  public async registerServer(server: MCPServer): Promise<void> {
    // Implementation with proper error handling
    try {
      await this.validateServer(server);
      this.servers.set(server.name, server);
      this.logger.info(`Server ${server.name} registered successfully`);
    } catch (error) {
      this.logger.error(`Failed to register server ${server.name}:`, error);
      throw new ServerRegistrationError(error.message);
    }
  }
}
```

### Error Handling Patterns
```typescript
// errors/mcp-errors.ts
export class MCPError extends Error {
  constructor(
    message: string,
    public readonly code: string,
    public readonly context?: Record<string, any>
  ) {
    super(message);
    this.name = 'MCPError';
  }
}

// Usage in services
export class MCPCommunicationService {
  async sendRequest<T>(request: MCPRequest): Promise<T> {
    try {
      const response = await this.transport.send(request);
      return this.validateResponse<T>(response);
    } catch (error) {
      if (error instanceof MCPError) {
        throw error;
      }
      throw new MCPError(
        'Communication failed',
        'COMMUNICATION_ERROR',
        { originalError: error, request }
      );
    }
  }
}
```

### Configuration Management
```typescript
// config/environment.config.ts
export const EnvironmentConfig = {
  development: {
    mcpServers: {
      maxConnections: 10,
      timeout: 5000,
      retryAttempts: 3
    },
    logging: {
      level: 'debug',
      format: 'json'
    }
  },
  production: {
    mcpServers: {
      maxConnections: 100,
      timeout: 10000,
      retryAttempts: 5
    },
    logging: {
      level: 'info',
      format: 'structured'
    }
  }
};
```

## Testing Protocols

### Unit Testing Standards
```typescript
// tests/unit/mcp-server-manager.test.ts
describe('MCPServerManager', () => {
  let manager: MCPServerManager;
  let mockLogger: jest.Mocked<ILogger>;
  
  beforeEach(() => {
    mockLogger = createMockLogger();
    manager = new MCPServerManager(testConfig, mockLogger);
  });
  
  describe('registerServer', () => {
    it('should register valid server successfully', async () => {
      // Arrange
      const mockServer = createMockServer();
      
      // Act
      await manager.registerServer(mockServer);
      
      // Assert
      expect(manager.getServer(mockServer.name)).toBe(mockServer);
      expect(mockLogger.info).toHaveBeenCalledWith(
        expect.stringContaining('registered successfully')
      );
    });
    
    it('should throw error for invalid server', async () => {
      // Arrange
      const invalidServer = createInvalidMockServer();
      
      // Act & Assert
      await expect(manager.registerServer(invalidServer))
        .rejects.toThrow(ServerRegistrationError);
    });
  });
});
```

### Integration Testing
```typescript
// tests/integration/mcp-communication.test.ts
describe('MCP Communication Integration', () => {
  let testServer: MCPTestServer;
  let client: MCPClient;
  
  beforeAll(async () => {
    testServer = await createTestMCPServer();
    client = new MCPClient(testServerConfig);
    await client.connect();
  });
  
  afterAll(async () => {
    await client.disconnect();
    await testServer.stop();
  });
  
  it('should handle complete request-response cycle', async () => {
    // Test full MCP protocol flow
    const request = createTestRequest();
    const response = await client.sendRequest(request);
    
    expect(response).toMatchSchema(expectedResponseSchema);
    expect(response.data).toBeDefined();
  });
});
```

### E2E Testing
```bash
# Run E2E tests
npm run test:e2e

# Run specific E2E suite
npm run test:e2e -- --suite=mcp-server-lifecycle

# Run with visual regression testing
npm run test:e2e:visual
```

## Git Workflow

### Branch Naming Convention
```bash
# Feature branches
feature/mcp-server-discovery
feature/protocol-validation
feature/ui-mcp-management

# Bug fix branches
bugfix/connection-timeout-issue
bugfix/memory-leak-in-transport

# Release branches
release/v1.0.0
release/v1.1.0

# Hotfix branches
hotfix/critical-security-patch
```

### Commit Message Standards
```bash
# Format: type(scope): description
feat(mcp): add server auto-discovery mechanism
fix(transport): resolve WebSocket connection timeout
docs(api): update MCP protocol documentation
test(unit): add comprehensive server manager tests
refactor(core): improve error handling architecture
```

### Pull Request Process
```markdown
## PR Template

### Description
Brief description of changes and motivation.

### Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

### Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] E2E tests pass
- [ ] Manual testing completed

### Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new ESLint warnings
```

## Feature Implementation

### 1. MCP Server Integration
```typescript
// Step 1: Define server interface
interface CustomMCPServer extends MCPServer {
  readonly customCapabilities: CustomCapability[];
  initializeCustomFeatures(): Promise<void>;
}

// Step 2: Implement server class
export class CustomMCPServerImpl implements CustomMCPServer {
  constructor(private config: CustomServerConfig) {}
  
  async initialize(): Promise<void> {
    await this.setupTransport();
    await this.registerCapabilities();
    await this.initializeCustomFeatures();
  }
}

// Step 3: Register with manager
const server = new CustomMCPServerImpl(config);
await mcpManager.registerServer(server);
```

### 2. Protocol Handler Implementation
```typescript
// Step 1: Create protocol handler
export class CustomProtocolHandler implements IProtocolHandler {
  canHandle(message: MCPMessage): boolean {
    return message.type === 'custom-protocol';
  }
  
  async handle(message: MCPMessage): Promise<MCPResponse> {
    // Custom protocol logic
    return this.processCustomMessage(message);
  }
}

// Step 2: Register handler
protocolRegistry.registerHandler(new CustomProtocolHandler());
```

### 3. UI Component Development
```tsx
// components/MCPServerCard.tsx
export const MCPServerCard: React.FC<MCPServerCardProps> = ({
  server,
  onConnect,
  onDisconnect
}) => {
  const [status, setStatus] = useState<ConnectionStatus>('disconnected');
  
  return (
    <Card className="mcp-server-card">
      <CardHeader>
        <h3>{server.name}</h3>
        <Badge variant={status}>{status}</Badge>
      </CardHeader>
      <CardContent>
        <p>Capabilities: {server.capabilities.join(', ')}</p>
        <Button 
          onClick={status === 'connected' ? onDisconnect : onConnect}
          disabled={status === 'connecting'}
        >
          {status === 'connected' ? 'Disconnect' : 'Connect'}
        </Button>
      </CardContent>
    </Card>
  );
};
```

## Performance Guidelines

### Code Optimization
```typescript
// Use connection pooling
export class MCPConnectionPool {
  private pool: Map<string, MCPConnection[]> = new Map();
  
  async getConnection(serverId: string): Promise<MCPConnection> {
    const connections = this.pool.get(serverId) || [];
    const available = connections.find(conn => !conn.busy);
    
    if (available) {
      return available;
    }
    
    return this.createNewConnection(serverId);
  }
}

// Implement caching
export class MCPResponseCache {
  private cache = new LRUCache<string, MCPResponse>({
    max: 500,
    ttl: 1000 * 60 * 5 // 5 minutes
  });
  
  get(key: string): MCPResponse | undefined {
    return this.cache.get(key);
  }
}
```

### Memory Management
```typescript
// Proper cleanup in components
export const useMCPServer = (serverId: string) => {
  const [server, setServer] = useState<MCPServer | null>(null);
  
  useEffect(() => {
    const subscription = mcpManager.subscribeToServer(serverId, setServer);
    
    return () => {
      subscription.unsubscribe();
    };
  }, [serverId]);
  
  return server;
};
```

## Security Implementation

### Authentication
```typescript
// auth/mcp-auth.service.ts
export class MCPAuthService {
  async authenticateServer(credentials: ServerCredentials): Promise<AuthToken> {
    const token = await this.validateCredentials(credentials);
    return this.generateAuthToken(token);
  }
  
  async validateRequest(request: MCPRequest): Promise<boolean> {
    const token = this.extractToken(request);
    return this.verifyToken(token);
  }
}
```

### Input Validation
```typescript
// validation/mcp-validators.ts
export const MCPRequestSchema = z.object({
  jsonrpc: z.literal('2.0'),
  method: z.string().min(1),
  params: z.record(z.any()).optional(),
  id: z.union([z.string(), z.number()]).optional()
});

export function validateMCPRequest(request: unknown): MCPRequest {
  return MCPRequestSchema.parse(request);
}
```

## Documentation Standards

### API Documentation
```typescript
/**
 * Registers a new MCP server with the manager
 * @param server - The MCP server instance to register
 * @param options - Optional configuration for registration
 * @returns Promise that resolves when server is registered
 * @throws {ServerRegistrationError} When server validation fails
 * @example
 * ```typescript
 * const server = new FilesystemServer(config);
 * await manager.registerServer(server, { autoConnect: true });
 * ```
 */
async registerServer(
  server: MCPServer, 
  options?: ServerRegistrationOptions
): Promise<void>
```

### README Template
```markdown
# Feature Name

## Description
Brief description of the feature and its purpose.

## Installation
```bash
npm install @nextmcp/feature-name
```

## Usage
```typescript
import { FeatureName } from '@nextmcp/feature-name';

const feature = new FeatureName(config);
await feature.initialize();
```

## Configuration
See [Configuration Guide](./docs/configuration.md)

## API Reference
See [API Documentation](./docs/api.md)
```

This developer guide provides the foundation for implementing NEXTMCP features following specification-driven development principles. Follow these patterns consistently across all development work.