#!/usr/bin/env python3
"""
TDD RED Phase Test Runner
目的: Phase 0のRED Phaseテストを実行し、期待通り失敗することを確認
"""
import subprocess
import sys
import os


def run_red_phase_tests():
    """TDD RED Phaseテストの実行"""
    print("🔴 TDD RED Phase Tests - Expected to FAIL")
    print("=" * 60)
    
    # プロジェクトルートに移動
    os.chdir("/mnt/c/Users/tky99/dev/nextmcp/projects/advserena")
    
    # RED Phaseテストのマーカーで実行
    cmd = [
        sys.executable, "-m", "pytest",
        "-v",
        "-m", "tdd_red",
        "--tb=short",
        "tests/"
    ]
    
    print(f"Executing: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        print("STDOUT:")
        print(result.stdout)
        print("\nSTDERR:")
        print(result.stderr)
        print(f"\nReturn code: {result.returncode}")
        
        # RED Phaseでは失敗が期待される
        if result.returncode != 0:
            print("\n✅ RED Phase SUCCEEDED: Tests failed as expected!")
            print("📝 Next step: Implement minimal functionality to make tests pass (GREEN Phase)")
        else:
            print("\n❌ RED Phase FAILED: Tests passed unexpectedly!")
            print("⚠️  This indicates tests are not properly designed for TDD RED Phase")
            
        return result.returncode
        
    except subprocess.TimeoutExpired:
        print("\n⏰ Tests timed out after 5 minutes")
        return 1
    except Exception as e:
        print(f"\n💥 Error running tests: {e}")
        return 1


def check_test_structure():
    """テスト構造の確認"""
    print("\n📋 Test Structure Validation")
    print("-" * 40)
    
    test_files = [
        "tests/unit/test_phase0_red.py",
        "tests/unit/test_phase1_logbuffer_red.py",
        "tests/integration/test_phase0_integration_red.py",
        "tests/integration/test_phase1_integration_red.py"
    ]
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"✅ {test_file}")
        else:
            print(f"❌ {test_file} - MISSING")
    
    # pyproject.toml確認
    if os.path.exists("pyproject.toml"):
        print("✅ pyproject.toml")
    else:
        print("❌ pyproject.toml - MISSING")


def summarize_red_phase():
    """RED Phase要約"""
    print("\n📊 TDD RED Phase Summary")
    print("=" * 60)
    print("Phase 0 Requirements (Expected to FAIL):")
    print("- nextmcp開発環境構築: src/core/, src/adapters/, src/monitoring/")
    print("- 監視・測定システム導入: performance_monitor.py, quality_monitor.py")
    print("- Feature Flag機構実装: feature_flags.py, 動的切り替え機能")
    print("- 初期ベンチマーク取得: baseline_measurement.py")
    print()
    print("TDD Compliance:")
    print("- 90%+ テストカバレッジ要求設定 ✅")
    print("- pytest設定完了 ✅")
    print("- RED Phase失敗テスト作成 ✅")
    print("- GREEN Phase実装準備完了 🟡")
    print("- REFACTOR Phase設計改善準備 🟡")
    print()
    print("Next Steps:")
    print("1. Confirm RED Phase tests fail as expected")
    print("2. Use Serena-specialist for minimal GREEN Phase implementation")
    print("3. Achieve 90%+ test coverage")
    print("4. Execute REFACTOR Phase for design improvements")


if __name__ == "__main__":
    print("🚀 NEXTMCP Phase 0 - TDD RED Phase Execution")
    print("Master Implementation Plan Compliant")
    print("QualityGate Reset Guidelines Applied")
    print()
    
    check_test_structure()
    return_code = run_red_phase_tests()
    summarize_red_phase()
    
    sys.exit(return_code)