"""
Unit Tests Package
==================

NEXTMCP単体テストパッケージ

TDD RED Phase Configuration:
- すべてのunitテストは実装モジュールのImportErrorで失敗
- pytest.mark.unitマーカーで識別
- Phase 0実装完了後にGREEN Phaseに移行

Usage:
    pytest tests/unit/ -m unit
    pytest tests/unit/ -m "unit and not slow"
"""

# Unit test specific configuration
UNIT_TEST_TIMEOUT = 5  # 5秒でタイムアウト
UNIT_TEST_COVERAGE_TARGET = 95  # 単体テストは95%カバレッジを要求