# Suggested Commands for advserena Project

## Project Navigation
```bash
[advserena]                     # Switch to Advanced Serena project (auto-loads handover.md)
[advserena:phase1]              # Phase 1 LogBuffer改善実装開始
[advserena:status]              # 現在のフェーズ状況確認
[advserena:test]                # 全テスト実行 (Phase 0保護確認含む)
[advserena:coverage]            # カバレッジ確認
[advserena:qg]                  # QualityGate監査実行
[advserena:preserve]            # Phase 0品質保護確認
[advserena:rollback]            # 緊急ロールバック (Phase 0状態復帰)
```

## Testing Commands
```bash
# Run all tests
python -m pytest

# Run specific test categories
python -m pytest -m unit                    # Unit tests only
python -m pytest -m integration             # Integration tests only
python -m pytest -m performance             # Performance tests only

# Run TDD phase-specific tests
python -m pytest -m tdd_red                 # TDD RED phase tests
python -m pytest -m tdd_green               # TDD GREEN phase tests
python -m pytest -m tdd_refactor            # TDD REFACTOR phase tests

# Run tests with coverage
python -m pytest --cov=src --cov-report=html --cov-report=term

# Run Phase 0 protection tests (critical)
python run_red_phase_tests.py

# Parallel test execution
python -m pytest -n auto
```

## Code Quality Commands
```bash
# Format code
black src/ tests/

# Sort imports  
isort src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/

# Run all quality checks
black src/ tests/ && isort src/ tests/ && flake8 src/ tests/ && mypy src/

# Pre-commit hooks
pre-commit run --all-files
```

## Development Commands
```bash
# Install dependencies
pip install -e .
pip install -e ".[dev,test]"

# Check project structure
python -c "import nextmcp; print('Import successful')"

# Run API server (if applicable)
uvicorn src.api.main:app --reload

# Performance monitoring
python -m src.monitoring.performance_monitor
```

## System Commands (Linux-specific)
```bash
# File operations
ls -la                          # List files with details
find . -name "*.py" -type f     # Find Python files
grep -r "pattern" src/          # Search in source code
cd /mnt/c/Users/tky99/DEV/nextmcp/projects/advserena/

# Git operations
git status
git add .
git commit -m "message"
git push origin main

# Process monitoring
ps aux | grep python
top -p $(pgrep -f python)
```

## Task Completion Workflow
1. **Before Implementation**: Read handover.md completely
2. **During Implementation**: Use feature flags, maintain TDD
3. **After Implementation**: Run quality checks, update handover.md
4. **Session End**: Execute [advserena:qg] quality audit

## Emergency Commands
```bash
# Phase 0 Quality Protection
python -m pytest tests/unit/test_phase0_*.py  # Verify Phase 0 integrity

# Feature Flag Safe Mode
python -c "from src.core.feature_flags import FeatureFlags; FeatureFlags.disable_all()"

# Quick rollback to Phase 0 state
git checkout HEAD~1  # If needed for emergency rollback
```

## Critical Reminders
- **NEVER**: Implement without tests first
- **NEVER**: Use non-Serena MCPs for implementation
- **ALWAYS**: Preserve Phase 0 achievements (95% CONDITIONAL PASS)
- **ALWAYS**: Use feature flag control for new implementations