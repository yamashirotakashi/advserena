# Advanced Serena MCP Project Overview

## Project Purpose
Advanced Serena MCP改善実装プロジェクト (advserena) - Serena MCPの4つの根本問題解決による120-180%効率改善を目指す独立プロジェクト

### Core Problems to Solve
1. LogBuffer制限（10,000行制限）
2. LSP依存性（環境固有エラー）
3. 応答遅延（30秒～2分処理時間）
4. メモリ効率（600MB+使用量）

### ROI Target
+120-180% Serena MCP効率改善

## Project Structure
```
/mnt/c/Users/tky99/DEV/nextmcp/projects/advserena/
├── CLAUDE.md                   # プロジェクト設定
├── handover.md                 # セッション継続記録
├── pyproject.toml              # プロジェクト構成
├── run_red_phase_tests.py      # テスト実行スクリプト
├── docs/                       # 包括的技術ドキュメント
│   ├── 01_implementation_plan/  # Master plan with 5 critical rules
│   ├── 02_phase_specifications/ # Detailed phase specs
│   ├── 03_technical_architecture/ # Technical architecture
│   ├── 04_quality_standards/    # Quality standards & gates
│   ├── 05_implementation_guides/ # Developer guides
│   └── 06_api_specifications/   # API specifications
├── src/                        # Advanced Serena MCP実装
│   ├── core/                   # Feature Flag、LogBuffer、LSP
│   ├── adapters/               # Serena互換、QualityGate統合
│   └── monitoring/             # パフォーマンス・品質監視
└── tests/                      # Phase 0: 95% CONDITIONAL PASS
    ├── unit/                   # 基盤確立テスト (35テスト, 完了)
    ├── integration/            # 統合テスト
    └── performance/            # パフォーマンステスト
```

## Current Status (2025-08-16)
- **Phase 0**: 95% CONDITIONAL PASS達成済み - 35テスト実装、TDD厳守
- **現在**: Phase 1 LogBuffer改善実装準備中
- **実装方針**: Feature Flag制御、段階的改善、品質厳守

## Tech Stack
- **Language**: Python 3.11+
- **Testing**: pytest (35 tests completed in Phase 0)
- **Quality Tools**: black, isort, flake8, mypy, pre-commit
- **Framework**: FastAPI, uvicorn for API components
- **LSP**: python-lsp-server integration
- **Monitoring**: prometheus-client, psutil
- **Development**: TDD-strict enforcement

## Project Type
Independent project under NEXTMCP Framework with protected Phase 0 achievements