# Phase 1: LogBuffer適応的拡張詳細仕様書

## 1. 目標と成果物

### 1.1 Phase目標
- 適応的ウィンドウイング + バックプレッシャー制御による効率的なバッファ管理
- ディスク/ストレージスピル機能によるメモリ不足時の安全な退避
- Canary展開（5-10%トラフィック）による段階的リスク軽減
- QG承認基準（機能回帰0件、レイテンシ+5%以内）の達成

### 1.2 主要成果物
- **適応的LogBuffer**: 動的サイズ調整・バックプレッシャー制御
- **ディスクスピル機能**: メモリ限界時の自動退避システム
- **Canary展開システム**: 段階的ロールアウト基盤
- **パフォーマンス監視**: レイテンシ・スループット詳細監視
- **品質ゲート**: QG自動承認システム

## 2. 技術要件

### 2.1 適応的LogBuffer設計
```python
# adaptive_log_buffer.py
import asyncio
import time
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from collections import deque
import psutil

@dataclass
class BufferMetrics:
    """バッファメトリクス"""
    size: int = 0
    max_size: int = 1000
    avg_processing_time: float = 0.0
    pressure_ratio: float = 0.0  # 0.0-1.0
    spill_count: int = 0
    last_adjustment: float = field(default_factory=time.time)

class AdaptiveLogBuffer:
    def __init__(self, 
                 initial_size: int = 1000,
                 min_size: int = 100,
                 max_size: int = 10000,
                 spill_threshold: float = 0.8):
        self.buffer = deque(maxlen=initial_size)
        self.metrics = BufferMetrics(max_size=initial_size)
        self.min_size = min_size
        self.max_size = max_size
        self.spill_threshold = spill_threshold
        self.spill_manager = DiskSpillManager()
        self.adjustment_lock = asyncio.Lock()
        
    async def add_log(self, log_entry: dict) -> bool:
        """ログエントリ追加（バックプレッシャー考慮）"""
        current_pressure = self._calculate_pressure()
        
        # バックプレッシャー制御
        if current_pressure > 0.9:
            await self._apply_backpressure(current_pressure)
            return False
        
        # スピル判定
        if current_pressure > self.spill_threshold:
            await self._trigger_spill()
        
        # バッファ追加
        self.buffer.append({
            **log_entry,
            'timestamp': time.time(),
            'pressure_at_entry': current_pressure
        })
        
        # 適応的サイズ調整
        await self._adjust_buffer_size()
        return True
    
    def _calculate_pressure(self) -> float:
        """バッファ圧力計算"""
        size_pressure = len(self.buffer) / self.buffer.maxlen
        memory_pressure = self._get_memory_pressure()
        processing_pressure = self._get_processing_pressure()
        
        return max(size_pressure, memory_pressure, processing_pressure)
    
    def _get_memory_pressure(self) -> float:
        """メモリ圧力取得"""
        memory = psutil.virtual_memory()
        return memory.percent / 100.0
    
    def _get_processing_pressure(self) -> float:
        """処理圧力取得（処理時間ベース）"""
        if self.metrics.avg_processing_time == 0:
            return 0.0
        
        # 目標処理時間を超過している場合の圧力
        target_time = 0.1  # 100ms
        return min(1.0, self.metrics.avg_processing_time / target_time)
    
    async def _apply_backpressure(self, pressure: float):
        """バックプレッシャー適用"""
        # 圧力に応じた遅延
        delay = pressure * 0.01  # 最大10ms遅延
        await asyncio.sleep(delay)
        
        # メトリクス記録
        self.metrics.pressure_ratio = pressure
    
    async def _trigger_spill(self):
        """ディスクスピル実行"""
        if len(self.buffer) < self.buffer.maxlen * 0.5:
            return
        
        # 古いエントリの半分をディスクに退避
        spill_count = len(self.buffer) // 2
        spilled_entries = []
        
        for _ in range(spill_count):
            if self.buffer:
                spilled_entries.append(self.buffer.popleft())
        
        await self.spill_manager.spill_to_disk(spilled_entries)
        self.metrics.spill_count += len(spilled_entries)
    
    async def _adjust_buffer_size(self):
        """適応的バッファサイズ調整"""
        async with self.adjustment_lock:
            now = time.time()
            if now - self.metrics.last_adjustment < 5.0:  # 5秒間隔
                return
            
            current_pressure = self._calculate_pressure()
            current_size = self.buffer.maxlen
            
            # サイズ調整ロジック
            if current_pressure > 0.8 and current_size < self.max_size:
                # 圧力高：サイズ拡大
                new_size = min(self.max_size, int(current_size * 1.2))
            elif current_pressure < 0.3 and current_size > self.min_size:
                # 圧力低：サイズ縮小
                new_size = max(self.min_size, int(current_size * 0.8))
            else:
                return
            
            # バッファ再構築
            old_buffer = list(self.buffer)
            self.buffer = deque(old_buffer, maxlen=new_size)
            self.metrics.max_size = new_size
            self.metrics.last_adjustment = now
```

### 2.2 ディスクスピル機能
```python
# disk_spill_manager.py
import aiofiles
import pickle
import tempfile
import os
from pathlib import Path
import asyncio
from typing import List, Dict

class DiskSpillManager:
    def __init__(self, spill_dir: str = None):
        self.spill_dir = Path(spill_dir or tempfile.gettempdir()) / "nextmcp_spill"
        self.spill_dir.mkdir(exist_ok=True)
        self.spill_files = []
        self.compression_enabled = True
        
    async def spill_to_disk(self, entries: List[Dict]) -> str:
        """エントリをディスクに退避"""
        if not entries:
            return ""
        
        timestamp = time.time()
        filename = f"spill_{timestamp}_{len(entries)}.pkl"
        filepath = self.spill_dir / filename
        
        try:
            # 非同期でシリアライズ・保存
            data = {
                'entries': entries,
                'timestamp': timestamp,
                'count': len(entries),
                'metadata': {
                    'version': '1.0',
                    'compression': self.compression_enabled
                }
            }
            
            async with aiofiles.open(filepath, 'wb') as f:
                if self.compression_enabled:
                    import gzip
                    compressed_data = gzip.compress(pickle.dumps(data))
                    await f.write(compressed_data)
                else:
                    await f.write(pickle.dumps(data))
            
            self.spill_files.append(filepath)
            
            # 古いスピルファイルの自動削除（24時間経過）
            await self._cleanup_old_spills()
            
            return str(filepath)
            
        except Exception as e:
            print(f"Spill to disk failed: {e}")
            return ""
    
    async def restore_from_disk(self, filepath: str) -> List[Dict]:
        """ディスクからエントリを復元"""
        try:
            async with aiofiles.open(filepath, 'rb') as f:
                raw_data = await f.read()
                
            if self.compression_enabled:
                import gzip
                data = pickle.loads(gzip.decompress(raw_data))
            else:
                data = pickle.loads(raw_data)
                
            return data.get('entries', [])
            
        except Exception as e:
            print(f"Restore from disk failed: {e}")
            return []
    
    async def _cleanup_old_spills(self):
        """古いスピルファイルのクリーンアップ"""
        cutoff_time = time.time() - (24 * 3600)  # 24時間前
        
        for filepath in self.spill_files.copy():
            try:
                if filepath.stat().st_mtime < cutoff_time:
                    filepath.unlink()
                    self.spill_files.remove(filepath)
            except FileNotFoundError:
                self.spill_files.remove(filepath)
```

### 2.3 Canary展開システム
```python
# canary_deployment.py
import random
import hashlib
from typing import Dict, Set
from dataclasses import dataclass

@dataclass
class CanaryConfig:
    """Canary展開設定"""
    percentage: float = 5.0  # 5%から開始
    max_percentage: float = 100.0
    increment_step: float = 5.0
    stability_duration: int = 300  # 5分間安定必要
    rollback_threshold: float = 0.02  # 2%エラー率でロールバック

class CanaryManager:
    def __init__(self, config: CanaryConfig):
        self.config = config
        self.current_percentage = 0.0
        self.canary_users: Set[str] = set()
        self.metrics_collector = CanaryMetricsCollector()
        self.start_time = None
        
    def should_use_canary(self, user_id: str = None, session_id: str = None) -> bool:
        """Canary版を使用するかの判定"""
        if self.current_percentage == 0:
            return False
            
        if self.current_percentage >= 100:
            return True
        
        # 一貫性のためのハッシュベース判定
        identifier = user_id or session_id or "anonymous"
        hash_value = hashlib.md5(identifier.encode()).hexdigest()
        hash_int = int(hash_value[:8], 16)
        percentage_bucket = (hash_int % 10000) / 100.0  # 0-99.99%
        
        is_canary = percentage_bucket < self.current_percentage
        
        if is_canary:
            self.canary_users.add(identifier)
            
        return is_canary
    
    async def promote_canary(self) -> bool:
        """Canary版の段階的プロモーション"""
        if not await self._check_stability():
            return False
            
        old_percentage = self.current_percentage
        self.current_percentage = min(
            self.config.max_percentage,
            self.current_percentage + self.config.increment_step
        )
        
        print(f"Canary promoted: {old_percentage}% -> {self.current_percentage}%")
        return True
    
    async def rollback_canary(self, reason: str):
        """Canary版のロールバック"""
        print(f"Canary rollback initiated: {reason}")
        self.current_percentage = 0.0
        self.canary_users.clear()
        
        # メトリクス記録
        await self.metrics_collector.record_rollback(reason)
    
    async def _check_stability(self) -> bool:
        """Canary版の安定性チェック"""
        metrics = await self.metrics_collector.get_canary_metrics()
        
        # エラー率チェック
        if metrics.error_rate > self.config.rollback_threshold:
            await self.rollback_canary(f"High error rate: {metrics.error_rate}")
            return False
        
        # レイテンシチェック（5%以内の増加許容）
        if metrics.latency_increase > 0.05:
            await self.rollback_canary(f"High latency increase: {metrics.latency_increase}")
            return False
        
        # 安定期間チェック
        if metrics.stable_duration < self.config.stability_duration:
            return False
            
        return True

class CanaryMetricsCollector:
    """Canary版のメトリクス収集"""
    
    async def get_canary_metrics(self):
        """Canary版メトリクス取得"""
        # Prometheusからメトリクス取得
        # 実装は監視基盤と連携
        pass
    
    async def record_rollback(self, reason: str):
        """ロールバック記録"""
        # 構造化ログとメトリクスに記録
        pass
```

## 3. 実装詳細

### 3.1 Phase 1 実装ステップ（2週間）

#### Week 1: 適応的LogBuffer実装
1. **Day 1-3**: 基本適応機能実装
   - 動的サイズ調整機能
   - バックプレッシャー制御基盤
   - メトリクス収集機能

2. **Day 4-5**: ディスクスピル機能実装
   - 非同期ディスク退避
   - 圧縮・復元機能
   - 自動クリーンアップ

3. **Day 6-7**: 性能最適化・テスト
   - メモリ使用量最適化
   - 非同期処理最適化
   - 単体テスト・統合テスト

#### Week 2: Canary展開・品質保証
1. **Day 8-10**: Canary展開システム実装
   - ハッシュベースユーザー分割
   - 段階的プロモーション機能
   - 自動ロールバック機能

2. **Day 11-12**: 監視・メトリクス強化
   - Canary版専用ダッシュボード
   - アラート設定強化
   - QG自動承認システム

3. **Day 13-14**: 統合テスト・本番準備
   - エンドツーエンドテスト
   - 性能ベンチマーク
   - 本番環境デプロイ準備

### 3.2 ディレクトリ構造
```
/logbuffer/
├── adaptive_buffer.py          # 適応的バッファ
├── disk_spill.py              # ディスクスピル
├── canary_manager.py          # Canary展開管理
├── metrics_collector.py       # メトリクス収集
└── tests/
    ├── test_adaptive_buffer.py
    ├── test_disk_spill.py
    └── test_canary_manager.py

/monitoring/
├── logbuffer_dashboard.json   # Grafanaダッシュボード
├── canary_alerts.yml         # Canaryアラート設定
└── performance_slo.yml       # パフォーマンスSLO

/deployment/
├── canary_config.yml         # Canary設定
├── feature_flags.yml         # Feature Flag設定
└── rollback_procedures.md    # ロールバック手順
```

## 4. 受入基準

### 4.1 機能受入基準
- [ ] **適応的バッファ**: 負荷に応じたサイズ自動調整（min-max範囲内）
- [ ] **バックプレッシャー**: 高負荷時の適切な制御（遅延<10ms）
- [ ] **ディスクスピル**: メモリ不足時の自動退避（成功率>99%）
- [ ] **Canary展開**: 5%から段階的プロモーション（自動制御）
- [ ] **自動ロールバック**: 品質劣化時の即座復旧（<30秒）

### 4.2 性能受入基準
- [ ] **レイテンシ**: ベースライン比+5%以内
- [ ] **スループット**: ベースライン比-5%以内
- [ ] **メモリ使用量**: 適応制御により30%削減
- [ ] **ディスクI/O**: スピル時のI/O負荷<10MB/s
- [ ] **CPU使用率**: 制御オーバーヘッド<2%

### 4.3 信頼性受入基準
- [ ] **可用性**: 99.9%以上（Canary展開中含む）
- [ ] **データ完整性**: ログ損失率<0.01%
- [ ] **復旧時間**: 障害発生から復旧まで<30秒
- [ ] **スピル復元**: ディスクからの復元成功率>99.9%

## 5. リスク管理

### 5.1 技術リスク
| リスク | 影響度 | 発生確率 | 対策 |
|--------|--------|----------|------|
| 適応制御の発振 | 高 | 中 | ヒステリシス実装、調整間隔制限 |
| ディスク容量不足 | 高 | 中 | 自動クリーンアップ、容量監視 |
| Canary判定不整合 | 中 | 低 | ハッシュベース一貫性保証 |
| メモリリーク | 高 | 低 | 定期メモリプロファイリング |

### 5.2 運用リスク
| リスク | 影響度 | 発生確率 | 対策 |
|--------|--------|----------|------|
| 性能劣化の見落とし | 高 | 中 | 自動アラート、QG基準厳格化 |
| ロールバック判定遅延 | 中 | 中 | リアルタイム監視、しきい値調整 |
| Canary率設定ミス | 中 | 低 | 段階的増加の自動化 |

## 6. ロールバック条件

### 6.1 自動ロールバック条件
- エラー率が2%を超過
- レイテンシがベースライン比+10%を超過
- メモリ使用量が設定上限を超過
- ディスク容量が90%を超過

### 6.2 手動ロールバック判断基準
- ユーザーからの品質問題報告
- 予期しない動作パターンの検出
- 運用チームからの懸念表明
- ビジネス指標の悪化

## 7. 成功指標

### 7.1 定量指標
- **メモリ効率**: 30%向上
- **応答性能**: 遅延5%以内増加
- **安定性**: 可用性99.9%達成
- **運用効率**: 障害対応時間50%短縮

### 7.2 品質指標
- **機能回帰**: 0件
- **データ整合性**: 99.99%維持
- **Canary成功率**: 95%以上
- **ロールバック成功率**: 100%

## 8. 次フェーズへの前提条件

### 8.1 Phase 2移行条件
- [ ] 全受入基準クリア
- [ ] 14日間の安定稼働実績
- [ ] QG承認基準達成
- [ ] Canary展開100%完了
- [ ] パフォーマンス目標達成

### 8.2 Phase 2準備事項
- LSP統合用の監視指標追加
- python-lsp-specialist連携API設計
- シャドウモード実行基盤準備
- ROI測定基盤確立

## 9. 実装チェックリスト

### 9.1 適応的バッファ
- [ ] 動的サイズ調整実装
- [ ] バックプレッシャー制御実装
- [ ] メトリクス収集実装
- [ ] 性能テスト実行

### 9.2 ディスクスピル
- [ ] 非同期退避機能実装
- [ ] 圧縮・復元機能実装
- [ ] 自動クリーンアップ実装
- [ ] 障害テスト実行

### 9.3 Canary展開
- [ ] ユーザー分割機能実装
- [ ] 段階的プロモーション実装
- [ ] 自動ロールバック実装
- [ ] 監視ダッシュボード構築

### 9.4 品質保証
- [ ] QG自動承認システム実装
- [ ] 性能ベンチマーク実行
- [ ] エンドツーエンドテスト実行
- [ ] 本番環境検証完了