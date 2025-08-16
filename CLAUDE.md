# Advanced Serena MCP Project Configuration

**Project**: Advanced Serena MCP改善実装 (独立プロジェクト)
**Project Code**: advserena  
**Last Updated**: 2025-08-16

## 🏗️ Project Overview

### Advanced Serena MCP改善実装プロジェクト
- **実装場所**: `/nextmcp/projects/advserena/`
- **目的**: Serena MCPの4つの根本問題解決による120-180%効率改善
  1. LogBuffer制限（10,000行制限）
  2. LSP依存性（環境固有エラー）
  3. 応答遅延（30秒～2分処理時間）
  4. メモリ効率（600MB+使用量）

### 🎯 独立プロジェクト位置付け
- **Phase 0**: **95% CONDITIONAL PASS達成済み** - 35テスト実装、TDD厳守
- **現在**: Phase 1 LogBuffer改善実装準備中
- **ROI目標**: +120-180% Serena MCP効率改善
- **実装方針**: Feature Flag制御、段階的改善、品質厳守

## 📋 Project Context & Inheritance

### Global Rules Inheritance
```markdown
# Inherit global development rules
@../../CLAUDE.md

# Project-specific overrides and additions follow below
```

### Project-Specific Rules
1. **Advanced Serena Exclusive Implementation**
   - Serena MCP改善に特化した実装
   - Phase 0で確立されたTDD品質基準維持
   - Feature Flag制御による安全な段階実装

2. **Phase-based Quality Management**
   - Phase 0: 95% CONDITIONAL PASS **継承保持**
   - Phase 1以降: 段階的品質ゲート管理
   - 後退のない品質改善サイクル

## 🎯 Project Structure & Navigation

### Core Directories
```
/mnt/c/Users/tky99/DEV/nextmcp/projects/advserena/
├── CLAUDE.md                           # このファイル (プロジェクト設定)
├── handover.md                         # セッション継続記録 (Phase 0完了状態)
├── pyproject.toml                      # プロジェクト構成
├── run_red_phase_tests.py              # テスト実行スクリプト
├── .coverage                           # テストカバレッジデータ
├── docs/                               # 包括的技術ドキュメント
│   ├── 01_implementation_plan/         # Master plan with 5 critical rules
│   ├── 02_phase_specifications/        # Detailed phase specs
│   ├── 03_technical_architecture/      # Technical architecture
│   ├── 04_quality_standards/          # Quality standards & gates
│   ├── 05_implementation_guides/       # Developer guides
│   └── 06_api_specifications/          # API specifications
├── src/                                # Advanced Serena MCP 実装
│   ├── core/                           # Feature Flag、LogBuffer、LSP
│   ├── adapters/                       # Serena互換、QualityGate統合
│   └── monitoring/                     # パフォーマンス・品質監視
└── tests/                              # **Phase 0: 95% CONDITIONAL PASS**
    ├── phase_0/                        # 基盤確立テスト (35テスト, 完了)
    ├── phase_1/                        # LogBuffer改善テスト (準備中)
    ├── phase_2/                        # LSP最適化テスト (計画中)
    └── integration/                    # 統合テスト (準備中)
```

## 🚀 Session Management Protocol

### [advserena] Command Behavior
When user types `[advserena]` to switch to this project:

1. **Auto-load handover.md** (MANDATORY)
   ```bash
   READ: /mnt/c/Users/tky99/DEV/nextmcp/projects/advserena/handover.md
   DISPLAY: Current project status, phase, and tasks
   CONFIRM: Phase 0 completion status (95% CONDITIONAL PASS)
   ```

2. **Session Resume Protocol**
   ```bash
   VERIFY: Previous session continuity
   CHECK: Current phase and completion status  
   VALIDATE: No critical blockers or issues
   CONFIRM: Ready to continue from Phase 0 completion
   ```

3. **Implementation Rules Reminder**
   ```bash
   ENFORCE: Feature Flag制御 - 段階的安全実装
   ENFORCE: Quality継承 - Phase 0品質基準維持
   ENFORCE: Phase management - 品質ゲート管理
   WARN: 品質後退は即座セッション停止
   ```

## 🛡️ Quality Enforcement

### Phase 0 Achievement Preservation
```python
# Phase 0成果の厳格保護
PHASE_0_ACHIEVEMENT = {
    "status": "95% CONDITIONAL PASS",
    "tests_count": 35,
    "coverage": "高水準",
    "tdd_compliance": "100%",
    "protected": True  # 絶対に後退させない
}

def implement_phase_1():
    assert preserve_phase_0_quality(), "Phase 0品質後退検出"
    assert feature_flag_controlled(), "Feature Flag制御必須"
    assert incremental_improvement(), "段階的改善原則遵守"
    return safe_implementation()
```

### Advanced Quality Gates
```yaml
phase_gates:
  phase_0:
    status: "95% CONDITIONAL PASS - PROTECTED"
    tests: 35
    quality: "PRESERVED"
  phase_1:
    - logbuffer_improvements_tested
    - performance_targets_met
    - no_phase_0_regressions  # 重要: Phase 0後退防止
    - roi_threshold_achieved
  phase_2:
    - lsp_hybrid_stable
    - reliability_improved
    - memory_usage_optimized
    - backward_compatibility_maintained
```

## 🎯 Special Commands & Workflows

### Project-Specific Shortcuts
```bash
[advserena]             # Switch to Advanced Serena project (auto-loads handover.md)
[advserena:phase1]      # Phase 1 LogBuffer改善実装開始
[advserena:status]      # 現在のフェーズ状況確認
[advserena:test]        # 全テスト実行 (Phase 0保護確認含む)
[advserena:coverage]    # カバレッジ確認
```

### Quality Assurance Commands
```bash
[advserena:qg]          # QualityGate監査実行
[advserena:preserve]    # Phase 0品質保護確認
[advserena:rollback]    # 緊急ロールバック (Phase 0状態復帰)
```

## 📊 Monitoring & Metrics

### ROI Tracking (Target: +120-180%)
- **Response Time**: Phase 0 baseline → Phase 1 30-80%削減目標
- **Success Rate**: 95%+ operation success 維持
- **Memory Usage**: Phase 0 baseline → 段階的最適化
- **Quality Metrics**: Phase 0: 95% CONDITIONAL PASS → Phase 1以降維持・向上

### Implementation Metrics
- **Feature Flag Coverage**: 100% controlled implementation
- **Backward Compatibility**: 100% Phase 0品質継承
- **Test Protection**: Phase 0の35テスト **絶対保護**

## 🚨 Critical Warnings & Guardrails

### Zero-Tolerance Violations
1. **Phase 0品質後退**: 即座にセッション終了・ロールバック実行
2. **Feature Flag未使用実装**: 段階制御なし実装禁止
3. **TDD原則違反**: Phase 0で確立された品質原則違反禁止

### Emergency Procedures
```bash
# Phase 0保護緊急手順
PHASE_0_PROTECTION: 品質後退検出時の即座復旧
QUALITY_ROLLBACK: Phase 0状態への完全復帰
SAFE_MODE: Feature Flagによる安全モード復帰
```

## 🔗 Integration Points

### Framework Integration
```python
# NEXTMCP Framework連携
FRAMEWORK_HOOKS = {
    'project_type': 'independent',  # 独立プロジェクト
    'parent_framework': '/nextmcp',
    'shared_resources': '/nextmcp/shared',
    'sibling_projects': ['/nextmcp/projects/bupserena']
}
```

### Cross-Project Dependencies
- **Framework**: `/nextmcp` - 統合管理・設定のみ
- **Sibling**: `/nextmcp/projects/bupserena` - 同等独立プロジェクト
- **Shared**: `/nextmcp/shared` - 共通ユーティリティ・リソース

---

## 📋 Compliance Checklist

### Pre-Session (MANDATORY)
- [ ] handover.md automatically loaded and read completely
- [ ] Phase 0 achievement status confirmed (95% CONDITIONAL PASS)
- [ ] Current phase and task status confirmed
- [ ] No quality regressions detected

### During Session (CONTINUOUS)
- [ ] Feature Flag controlled implementation
- [ ] Phase 0 quality baseline preservation
- [ ] Incremental improvement approach
- [ ] Quality monitoring: continuous compliance checking

### Post-Session (MANDATORY)
- [ ] Phase 0 quality protection confirmed
- [ ] handover.md updated with current status
- [ ] Next session priorities clearly defined
- [ ] Quality gate passage documented

---

**CRITICAL**: このCLAUDE.mdはAdvanced Serena MCPプロジェクトの独立設定を定義します。Phase 0で達成された95% CONDITIONAL PASSの品質は **絶対に後退させない** ことを最優先とします。

**AUTO-TRIGGER**: [advserena]コマンドで自動的にhandover.mdを読み込み、Phase 0完了状態からの継続セッション管理を実行します。