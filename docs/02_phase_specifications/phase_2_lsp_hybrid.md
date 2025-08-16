# Phase 2: LSPハイブリッド導入詳細仕様書

## 1. 目標と成果物

### 1.1 Phase目標
- python-lsp-specialistとの協調運用による高度な静的解析能力獲得
- シャドウモードでのサイドカー実行による安全な機能拡張
- 診断・修正提案の差分検証による品質向上定量化
- ROI累積+100%達成による投資対効果の明確化

### 1.2 主要成果物
- **LSPハイブリッドエンジン**: python-lsp-specialist + NextMCP統合システム
- **サイドカーアーキテクチャ**: 並行実行・影響分離システム
- **差分検証システム**: 診断結果・修正提案の自動比較機能
- **ROI測定基盤**: 定量的価値測定・レポートシステム
- **統合ダッシュボード**: LSP機能統合監視UI

## 2. 技術要件

### 2.1 LSPハイブリッドエンジン設計
```python
# lsp_hybrid_engine.py
import asyncio
from typing import Dict, List, Optional, Union
from dataclasses import dataclass
from enum import Enum
import json
import subprocess
from pathlib import Path

class LSPProvider(Enum):
    PYTHON_LSP_SPECIALIST = "python-lsp-specialist"
    NEXTMCP_NATIVE = "nextmcp-native"
    HYBRID = "hybrid"

@dataclass
class DiagnosticResult:
    """診断結果データ構造"""
    provider: LSPProvider
    file_path: str
    line: int
    column: int
    severity: str  # error, warning, info, hint
    message: str
    code: Optional[str] = None
    source: Optional[str] = None
    data: Optional[Dict] = None
    timestamp: float = 0.0
    
@dataclass
class FixSuggestion:
    """修正提案データ構造"""
    provider: LSPProvider
    diagnostic: DiagnosticResult
    description: str
    text_edits: List[Dict]
    confidence: float  # 0.0-1.0
    estimated_impact: str  # low, medium, high
    auto_applicable: bool = False

class LSPHybridEngine:
    def __init__(self, config: Dict):
        self.config = config
        self.python_lsp_client = PythonLSPClient(config.get('python_lsp', {}))
        self.nextmcp_analyzer = NextMCPAnalyzer(config.get('nextmcp', {}))
        self.shadow_mode = config.get('shadow_mode', True)
        self.comparison_engine = DiagnosticComparisonEngine()
        self.roi_tracker = ROITracker()
        
    async def analyze_file(self, file_path: str) -> Dict[str, List[DiagnosticResult]]:
        """ファイル解析（ハイブリッド実行）"""
        results = {}
        
        # 並行実行でパフォーマンス最適化
        tasks = []
        
        # Python LSP Specialist実行
        tasks.append(self._run_python_lsp_analysis(file_path))
        
        # NextMCP Native実行
        tasks.append(self._run_nextmcp_analysis(file_path))
        
        # 並行実行
        python_lsp_result, nextmcp_result = await asyncio.gather(*tasks)
        
        results[LSPProvider.PYTHON_LSP_SPECIALIST.value] = python_lsp_result
        results[LSPProvider.NEXTMCP_NATIVE.value] = nextmcp_result
        
        # シャドウモード: 比較分析実行
        if self.shadow_mode:
            comparison = await self.comparison_engine.compare_results(
                python_lsp_result, nextmcp_result
            )
            results['comparison'] = comparison
            
            # ROI計算
            roi_data = await self.roi_tracker.calculate_file_roi(
                file_path, python_lsp_result, nextmcp_result
            )
            results['roi'] = roi_data
        
        return results
    
    async def _run_python_lsp_analysis(self, file_path: str) -> List[DiagnosticResult]:
        """Python LSP Specialist実行"""
        try:
            # MCP経由でpython-lsp-specialistを呼び出し
            result = await self.python_lsp_client.analyze_file(file_path)
            
            return [
                DiagnosticResult(
                    provider=LSPProvider.PYTHON_LSP_SPECIALIST,
                    file_path=file_path,
                    line=diag.get('line', 0),
                    column=diag.get('column', 0),
                    severity=diag.get('severity', 'info'),
                    message=diag.get('message', ''),
                    code=diag.get('code'),
                    source='python-lsp-specialist',
                    timestamp=time.time()
                )
                for diag in result.get('diagnostics', [])
            ]
            
        except Exception as e:
            print(f"Python LSP analysis failed for {file_path}: {e}")
            return []
    
    async def _run_nextmcp_analysis(self, file_path: str) -> List[DiagnosticResult]:
        """NextMCP Native解析実行"""
        try:
            result = await self.nextmcp_analyzer.analyze_file(file_path)
            
            return [
                DiagnosticResult(
                    provider=LSPProvider.NEXTMCP_NATIVE,
                    file_path=file_path,
                    line=diag.get('line', 0),
                    column=diag.get('column', 0),
                    severity=diag.get('severity', 'info'),
                    message=diag.get('message', ''),
                    code=diag.get('code'),
                    source='nextmcp-native',
                    timestamp=time.time()
                )
                for diag in result.get('diagnostics', [])
            ]
            
        except Exception as e:
            print(f"NextMCP analysis failed for {file_path}: {e}")
            return []

class PythonLSPClient:
    """Python LSP Specialist MCPクライアント"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.mcp_endpoint = config.get('mcp_endpoint', 'mcp://python-lsp')
        
    async def analyze_file(self, file_path: str) -> Dict:
        """MCP経由でPython LSP Specialist解析実行"""
        try:
            # MCPクライアント経由で呼び出し
            # 実際の実装ではMCPプロトコルを使用
            cmd = [
                'python', '-m', 'mcp.client',
                '--server', self.mcp_endpoint,
                '--method', 'python_lsp_analyze_file',
                '--params', json.dumps({'file_path': file_path})
            ]
            
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await proc.communicate()
            
            if proc.returncode == 0:
                return json.loads(stdout.decode())
            else:
                raise Exception(f"LSP analysis failed: {stderr.decode()}")
                
        except Exception as e:
            print(f"Python LSP client error: {e}")
            return {'diagnostics': []}

class NextMCPAnalyzer:
    """NextMCP Native解析エンジン"""
    
    def __init__(self, config: Dict):
        self.config = config
        
    async def analyze_file(self, file_path: str) -> Dict:
        """NextMCP独自解析実行"""
        diagnostics = []
        
        try:
            # ファイル読み込み
            async with aiofiles.open(file_path, 'r') as f:
                content = await f.read()
            
            # NextMCP独自の解析ロジック
            diagnostics.extend(await self._analyze_performance_patterns(content, file_path))
            diagnostics.extend(await self._analyze_memory_patterns(content, file_path))
            diagnostics.extend(await self._analyze_async_patterns(content, file_path))
            
        except Exception as e:
            print(f"NextMCP analyzer error: {e}")
        
        return {'diagnostics': diagnostics}
    
    async def _analyze_performance_patterns(self, content: str, file_path: str) -> List[Dict]:
        """パフォーマンスパターン解析"""
        diagnostics = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            # 例: 同期I/O検出
            if 'open(' in line and 'async' not in line:
                diagnostics.append({
                    'line': i + 1,
                    'column': line.find('open('),
                    'severity': 'warning',
                    'message': 'Consider using aiofiles for async file operations',
                    'code': 'NEXTMCP_ASYNC_IO'
                })
            
            # 例: 時間のかかる処理の検出
            if 'time.sleep(' in line:
                diagnostics.append({
                    'line': i + 1,
                    'column': line.find('time.sleep('),
                    'severity': 'warning',
                    'message': 'Consider using asyncio.sleep() for non-blocking delay',
                    'code': 'NEXTMCP_BLOCKING_SLEEP'
                })
        
        return diagnostics
    
    async def _analyze_memory_patterns(self, content: str, file_path: str) -> List[Dict]:
        """メモリ使用パターン解析"""
        # メモリリーク可能性、大きなオブジェクトの生成等を検出
        return []
    
    async def _analyze_async_patterns(self, content: str, file_path: str) -> List[Dict]:
        """非同期パターン解析"""
        # await忘れ、asyncコルーチンの適切な処理等を検出
        return []
```

### 2.2 サイドカーアーキテクチャ
```python
# sidecar_manager.py
import asyncio
import docker
from typing import Dict, List
import json
import tempfile
from pathlib import Path

class SidecarManager:
    """サイドカー実行管理"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.docker_client = docker.from_env()
        self.running_sidecars = {}
        
    async def start_lsp_sidecar(self, project_path: str) -> str:
        """LSPサイドカー起動"""
        sidecar_id = f"lsp_sidecar_{hash(project_path)}"
        
        if sidecar_id in self.running_sidecars:
            return sidecar_id
        
        try:
            # Dockerコンテナでサイドカー実行
            container = self.docker_client.containers.run(
                'nextmcp/python-lsp-sidecar:latest',
                detach=True,
                volumes={
                    project_path: {'bind': '/workspace', 'mode': 'ro'},
                    tempfile.gettempdir(): {'bind': '/tmp', 'mode': 'rw'}
                },
                environment={
                    'WORKSPACE_PATH': '/workspace',
                    'LSP_MODE': 'sidecar',
                    'SHADOW_MODE': 'true'
                },
                name=sidecar_id,
                remove=True  # 終了時自動削除
            )
            
            self.running_sidecars[sidecar_id] = {
                'container': container,
                'project_path': project_path,
                'start_time': time.time()
            }
            
            # 起動確認
            await self._wait_for_sidecar_ready(sidecar_id)
            
            return sidecar_id
            
        except Exception as e:
            print(f"Sidecar startup failed: {e}")
            raise
    
    async def execute_in_sidecar(self, sidecar_id: str, command: str, args: Dict) -> Dict:
        """サイドカー内でコマンド実行"""
        if sidecar_id not in self.running_sidecars:
            raise ValueError(f"Sidecar {sidecar_id} not found")
        
        container = self.running_sidecars[sidecar_id]['container']
        
        try:
            # コマンド実行
            exec_result = container.exec_run(
                f'python -m lsp_executor --command {command} --args {json.dumps(args)}',
                stdout=True,
                stderr=True
            )
            
            if exec_result.exit_code == 0:
                return json.loads(exec_result.output.decode())
            else:
                raise Exception(f"Sidecar execution failed: {exec_result.output.decode()}")
                
        except Exception as e:
            print(f"Sidecar execution error: {e}")
            return {'error': str(e)}
    
    async def stop_sidecar(self, sidecar_id: str):
        """サイドカー停止"""
        if sidecar_id in self.running_sidecars:
            container = self.running_sidecars[sidecar_id]['container']
            container.stop()
            del self.running_sidecars[sidecar_id]
    
    async def _wait_for_sidecar_ready(self, sidecar_id: str, timeout: int = 30):
        """サイドカー起動完了待機"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                result = await self.execute_in_sidecar(sidecar_id, 'health_check', {})
                if result.get('status') == 'ready':
                    return
            except:
                pass
            
            await asyncio.sleep(1)
        
        raise TimeoutError(f"Sidecar {sidecar_id} not ready within {timeout} seconds")
```

### 2.3 差分検証システム
```python
# diagnostic_comparison_engine.py
from typing import List, Dict, Tuple
from dataclasses import dataclass
import difflib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

@dataclass
class ComparisonResult:
    """診断結果比較結果"""
    unique_to_python_lsp: List[DiagnosticResult]
    unique_to_nextmcp: List[DiagnosticResult]
    common_diagnostics: List[Tuple[DiagnosticResult, DiagnosticResult]]
    similarity_score: float
    complementarity_score: float
    recommendation: str

class DiagnosticComparisonEngine:
    """診断結果比較エンジン"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')
        
    async def compare_results(self, 
                            python_lsp_results: List[DiagnosticResult],
                            nextmcp_results: List[DiagnosticResult]) -> ComparisonResult:
        """診断結果の詳細比較"""
        
        # 位置ベースマッチング
        python_lsp_by_pos = {(d.line, d.column): d for d in python_lsp_results}
        nextmcp_by_pos = {(d.line, d.column): d for d in nextmcp_results}
        
        common_positions = set(python_lsp_by_pos.keys()) & set(nextmcp_by_pos.keys())
        
        # 共通診断の詳細分析
        common_diagnostics = []
        for pos in common_positions:
            python_diag = python_lsp_by_pos[pos]
            nextmcp_diag = nextmcp_by_pos[pos]
            
            # メッセージ類似度計算
            similarity = self._calculate_message_similarity(
                python_diag.message, nextmcp_diag.message
            )
            
            if similarity > 0.3:  # 30%以上の類似度
                common_diagnostics.append((python_diag, nextmcp_diag))
        
        # 独自診断の特定
        common_pos_set = {pos for pos, _ in common_diagnostics}
        unique_to_python_lsp = [
            d for d in python_lsp_results 
            if (d.line, d.column) not in common_pos_set
        ]
        unique_to_nextmcp = [
            d for d in nextmcp_results 
            if (d.line, d.column) not in common_pos_set
        ]
        
        # 全体的な類似度計算
        overall_similarity = await self._calculate_overall_similarity(
            python_lsp_results, nextmcp_results
        )
        
        # 補完性スコア計算
        complementarity = await self._calculate_complementarity(
            unique_to_python_lsp, unique_to_nextmcp
        )
        
        # 推奨事項生成
        recommendation = await self._generate_recommendation(
            len(common_diagnostics), len(unique_to_python_lsp), 
            len(unique_to_nextmcp), overall_similarity, complementarity
        )
        
        return ComparisonResult(
            unique_to_python_lsp=unique_to_python_lsp,
            unique_to_nextmcp=unique_to_nextmcp,
            common_diagnostics=common_diagnostics,
            similarity_score=overall_similarity,
            complementarity_score=complementarity,
            recommendation=recommendation
        )
    
    def _calculate_message_similarity(self, msg1: str, msg2: str) -> float:
        """メッセージ類似度計算"""
        try:
            # TF-IDF ベクトル化
            tfidf_matrix = self.vectorizer.fit_transform([msg1, msg2])
            
            # コサイン類似度計算
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return similarity
            
        except:
            # フォールバック: 単純な文字列類似度
            return difflib.SequenceMatcher(None, msg1, msg2).ratio()
    
    async def _calculate_overall_similarity(self, 
                                          python_lsp_results: List[DiagnosticResult],
                                          nextmcp_results: List[DiagnosticResult]) -> float:
        """全体的な診断結果類似度計算"""
        if not python_lsp_results and not nextmcp_results:
            return 1.0
        
        if not python_lsp_results or not nextmcp_results:
            return 0.0
        
        # 重要度加重平均で計算
        python_severity_weights = self._calculate_severity_weights(python_lsp_results)
        nextmcp_severity_weights = self._calculate_severity_weights(nextmcp_results)
        
        # 重要度分布の類似度
        severity_similarity = 1.0 - abs(python_severity_weights - nextmcp_severity_weights).sum() / 2
        
        return severity_similarity
    
    def _calculate_severity_weights(self, diagnostics: List[DiagnosticResult]) -> Dict[str, float]:
        """診断結果の重要度分布計算"""
        severity_counts = {'error': 0, 'warning': 0, 'info': 0, 'hint': 0}
        
        for diag in diagnostics:
            severity_counts[diag.severity] += 1
        
        total = sum(severity_counts.values())
        if total == 0:
            return {k: 0.0 for k in severity_counts}
        
        return {k: v/total for k, v in severity_counts.items()}
    
    async def _calculate_complementarity(self, 
                                       unique_python: List[DiagnosticResult],
                                       unique_nextmcp: List[DiagnosticResult]) -> float:
        """補完性スコア計算"""
        # 各プロバイダーが独自に検出する価値のある診断の割合
        total_unique = len(unique_python) + len(unique_nextmcp)
        
        if total_unique == 0:
            return 0.0
        
        # 重要度考慮の補完性
        python_value = sum(self._severity_weight(d.severity) for d in unique_python)
        nextmcp_value = sum(self._severity_weight(d.severity) for d in unique_nextmcp)
        
        max_value = max(python_value, nextmcp_value)
        min_value = min(python_value, nextmcp_value)
        
        # バランスの取れた補完性を高く評価
        if max_value == 0:
            return 0.0
        
        balance_factor = min_value / max_value
        return balance_factor * min(1.0, (python_value + nextmcp_value) / 10.0)
    
    def _severity_weight(self, severity: str) -> float:
        """重要度の重み"""
        weights = {'error': 4.0, 'warning': 2.0, 'info': 1.0, 'hint': 0.5}
        return weights.get(severity, 1.0)
    
    async def _generate_recommendation(self, 
                                     common_count: int,
                                     python_unique_count: int,
                                     nextmcp_unique_count: int,
                                     similarity: float,
                                     complementarity: float) -> str:
        """推奨事項生成"""
        
        if similarity > 0.8 and complementarity < 0.2:
            return "High overlap, low complementarity. Consider consolidating to single provider."
        
        elif similarity < 0.3 and complementarity > 0.7:
            return "Low overlap, high complementarity. Hybrid approach highly recommended."
        
        elif python_unique_count > nextmcp_unique_count * 2:
            return "Python LSP provides significantly more unique insights. Prioritize Python LSP."
        
        elif nextmcp_unique_count > python_unique_count * 2:
            return "NextMCP provides significantly more unique insights. Prioritize NextMCP."
        
        else:
            return "Balanced contribution from both providers. Continue hybrid approach."
```

## 3. 実装詳細

### 3.1 Phase 2 実装ステップ（3週間）

#### Week 1: LSPハイブリッドエンジン構築
1. **Day 1-3**: ハイブリッドエンジン基盤実装
   - LSP Provider抽象化
   - 並行実行フレームワーク
   - 結果統合機能

2. **Day 4-5**: Python LSP Specialist統合
   - MCPクライアント実装
   - エラー処理・リトライ機能
   - 結果変換機能

3. **Day 6-7**: NextMCP Native解析実装
   - パフォーマンスパターン解析
   - メモリ使用パターン解析
   - 非同期パターン解析

#### Week 2: サイドカー・差分検証実装
1. **Day 8-10**: サイドカーアーキテクチャ実装
   - Docker環境構築
   - サイドカー管理機能
   - 分離実行環境

2. **Day 11-12**: 差分検証システム実装
   - 診断結果比較エンジン
   - 類似度計算機能
   - 推奨事項生成

3. **Day 13-14**: ROI測定基盤実装
   - 価値定量化ロジック
   - 統計収集機能
   - レポート生成

#### Week 3: 統合・最適化・検証
1. **Day 15-17**: システム統合・最適化
   - エンドツーエンド統合
   - パフォーマンス最適化
   - メモリ使用量最適化

2. **Day 18-19**: 監視・ダッシュボード構築
   - Grafana統合ダッシュボード
   - ROI可視化機能
   - アラート設定

3. **Day 20-21**: 検証・本番準備
   - 機能検証テスト
   - パフォーマンステスト
   - 本番環境準備

### 3.2 ディレクトリ構造
```
/lsp_hybrid/
├── engine/
│   ├── hybrid_engine.py          # ハイブリッドエンジン
│   ├── python_lsp_client.py      # Python LSP Specialist クライアント
│   └── nextmcp_analyzer.py       # NextMCP Native解析
├── sidecar/
│   ├── manager.py               # サイドカー管理
│   ├── Dockerfile              # サイドカー用Docker設定
│   └── executor.py             # サイドカー内実行ロジック
├── comparison/
│   ├── comparison_engine.py     # 差分検証エンジン
│   ├── similarity_calculator.py # 類似度計算
│   └── recommendation_generator.py # 推奨事項生成
├── roi/
│   ├── tracker.py              # ROI追跡
│   ├── calculator.py           # ROI計算
│   └── reporter.py             # ROIレポート生成
└── tests/
    ├── test_hybrid_engine.py
    ├── test_sidecar_manager.py
    └── test_comparison_engine.py

/monitoring/
├── lsp_hybrid_dashboard.json   # LSPハイブリッド監視ダッシュボード
├── roi_dashboard.json         # ROI可視化ダッシュボード
└── alerts/
    ├── lsp_performance.yml     # LSP性能アラート
    └── roi_tracking.yml        # ROI追跡アラート
```

## 4. 受入基準

### 4.1 機能受入基準
- [ ] **LSPハイブリッド実行**: 両プロバイダーの並行実行（成功率>99%）
- [ ] **サイドカー分離**: 影響分離された安全な実行環境
- [ ] **差分検証**: 診断結果の詳細比較・分析機能
- [ ] **ROI測定**: 定量的価値測定・累積+100%達成
- [ ] **シャドウモード**: 本番影響なしの並行実行

### 4.2 性能受入基準
- [ ] **解析時間**: シングルプロバイダー比+20%以内
- [ ] **メモリ使用量**: サイドカー分離によりメイン影響<5%
- [ ] **CPU使用率**: 並行実行オーバーヘッド<15%
- [ ] **ディスク使用量**: ログ・一時ファイル<1GB
- [ ] **ネットワーク**: サイドカー通信<10MB/h

### 4.3 品質受入基準
- [ ] **診断精度**: 両プロバイダー組み合わせで20%向上
- [ ] **誤検出率**: 10%削減
- [ ] **検出漏れ率**: 15%削減
- [ ] **修正提案精度**: 25%向上
- [ ] **ROI実績**: 累積+100%達成

## 5. リスク管理

### 5.1 技術リスク
| リスク | 影響度 | 発生確率 | 対策 |
|--------|--------|----------|------|
| LSP間の結果競合 | 中 | 中 | 優先度ルール、ユーザー選択UI |
| サイドカー起動失敗 | 高 | 低 | フォールバック機能、自動リトライ |
| メモリ不足 | 高 | 中 | サイドカー分離、リソース制限 |
| ROI計算精度 | 中 | 中 | 複数指標での検証、手動調整機能 |

### 5.2 運用リスク
| リスク | 影響度 | 発生確率 | 対策 |
|--------|--------|----------|------|
| 複雑性増大 | 中 | 高 | 段階的機能公開、文書整備 |
| 保守負荷増加 | 中 | 中 | 自動化推進、監視強化 |
| ユーザー混乱 | 低 | 中 | UI改善、ヘルプ機能充実 |

## 6. ロールバック条件

### 6.1 自動ロールバック条件
- 解析失敗率が5%を超過
- メモリ使用量が設定上限を超過
- サイドカー起動成功率が90%を下回る
- ROI累積値がマイナスに転じる

### 6.2 手動ロールバック判断基準
- ユーザビリティの著しい低下
- 保守負荷の予期しない増大
- LSP Provider間の深刻な競合
- ROI目標達成見込みなし

## 7. 成功指標

### 7.1 定量指標
- **診断精度**: 20%向上
- **検出網羅性**: 15%向上
- **ROI累積**: +100%達成
- **ユーザー満足度**: 25%向上

### 7.2 技術指標
- **可用性**: 99.5%以上
- **応答時間**: +20%以内増加
- **リソース効率**: メモリ使用最適化
- **拡張性**: 新LSPプロバイダー追加対応

## 8. 次フェーズへの前提条件

### 8.1 Phase 3移行条件
- [ ] 全受入基準クリア
- [ ] ROI目標+100%達成
- [ ] 21日間安定稼働実績
- [ ] ユーザー受入テスト合格
- [ ] 技術的負債解消

### 8.2 Phase 3準備事項（条件付き）
- Serena代替要件の明確化
- 互換性検証計画策定
- 段階的移行計画作成
- ユーザー影響分析実施

## 9. 実装チェックリスト

### 9.1 LSPハイブリッドエンジン
- [ ] ハイブリッドエンジン実装
- [ ] Python LSP Specialist統合
- [ ] NextMCP Native解析実装
- [ ] 並行実行最適化

### 9.2 サイドカーアーキテクチャ
- [ ] Docker環境構築
- [ ] サイドカー管理実装
- [ ] 分離実行環境構築
- [ ] 障害対応機能実装

### 9.3 差分検証・ROI
- [ ] 比較エンジン実装
- [ ] 類似度計算実装
- [ ] ROI測定実装
- [ ] レポート生成実装

### 9.4 監視・運用
- [ ] 統合ダッシュボード構築
- [ ] アラート設定
- [ ] 運用手順書作成
- [ ] ユーザードキュメント作成