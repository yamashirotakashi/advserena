"""
NEXTMCP Test Suite
=================

TDD RED Phase Test Configuration
- Phase 0: 基盤構築テスト（Feature Flags, Monitoring, Adapters）
- 意図的にImportErrorで失敗するテスト群
- 実装モジュール未存在のためのRED Phase

Test Structure:
- unit/: 単体テスト
- integration/: 統合テスト  
- phase_0/: Phase 0専用テスト
- performance/: パフォーマンステスト

Test Markers:
- @pytest.mark.unit: 単体テスト
- @pytest.mark.integration: 統合テスト
- @pytest.mark.phase_0: Phase 0テスト
- @pytest.mark.feature_flags: Feature Flag機能テスト
- @pytest.mark.monitoring: 監視機能テスト
- @pytest.mark.adapters: アダプター機能テスト
"""

import sys
from pathlib import Path

# テストルートディレクトリをPythonパスに追加
test_root = Path(__file__).parent
project_root = test_root.parent
src_path = project_root / "src"

if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

# TDD RED Phase設定
TDD_RED_PHASE = True
EXPECTED_IMPORT_ERRORS = [
    "nextmcp.core.feature_flags",
    "nextmcp.monitoring.system_monitor", 
    "nextmcp.adapters.base",
]

def is_red_phase_expected_failure(exc_info):
    """
    TDD RED Phase期間中、期待されるImportErrorかチェック
    
    Args:
        exc_info: pytest.ExceptionInfo
        
    Returns:
        bool: 期待される失敗の場合True
    """
    if not TDD_RED_PHASE:
        return False
        
    if exc_info.type is ImportError:
        error_msg = str(exc_info.value)
        return any(module in error_msg for module in EXPECTED_IMPORT_ERRORS)
    
    return False