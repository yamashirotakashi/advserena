"""
Integration Tests Package
=========================

NEXTMCP統合テストパッケージ

TDD RED Phase Configuration:
- 統合テストは複数コンポーネント間の連携をテスト
- pytest.mark.integrationマーカーで識別
- Phase 0実装完了後に段階的に有効化

Usage:
    pytest tests/integration/ -m integration
    pytest tests/integration/ -m "integration and not slow"
"""

# Integration test specific configuration
INTEGRATION_TEST_TIMEOUT = 30  # 30秒でタイムアウト
INTEGRATION_TEST_COVERAGE_TARGET = 85  # 統合テストは85%カバレッジを要求