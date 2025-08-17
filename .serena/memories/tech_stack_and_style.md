# Tech Stack and Code Style Guidelines

## Tech Stack

### Core Dependencies
- **Python**: 3.11+ (strictly enforced)
- **Testing Framework**: pytest>=7.4.0
  - pytest-cov>=4.1.0 (coverage reporting)
  - pytest-xdist>=3.3.0 (parallel testing)
  - pytest-mock>=3.11.0 (mocking)
  - pytest-asyncio>=0.21.0 (async testing)
  - pytest-benchmark>=4.0.0 (performance testing)
- **API Framework**: FastAPI>=0.104.0 + uvicorn>=0.24.0
- **Data Validation**: pydantic>=2.0.0
- **LSP Integration**: jedi>=0.19.0, python-lsp-server>=1.8.0
- **System Monitoring**: watchdog>=3.0.0, psutil>=5.9.0, prometheus-client>=0.17.0

### Development Tools
- **Code Formatting**: black>=23.0.0 (line-length: 88)
- **Import Sorting**: isort>=5.12.0 (black profile)
- **Linting**: flake8>=6.0.0
- **Type Checking**: mypy>=1.5.0 (strict mode)
- **Pre-commit Hooks**: pre-commit>=3.4.0

## Code Style and Conventions

### Python Style (Black Configuration)
```toml
[tool.black]
target-version = ["py311"]
line-length = 88
skip-string-normalization = true
```

### Import Organization (isort Configuration)
```toml
[tool.isort]
profile = "black"
multi_line_output = 3
line_length = 88
known_first_party = ["nextmcp"]
```

### Type Checking (mypy Configuration)
- **Strict typing enforced**: All functions must have type hints
- **Python version**: 3.11
- **Disallowed**: untyped definitions, incomplete definitions
- **Required**: typed decorators, explicit returns
- **Exception**: tests/* directory (relaxed typing allowed)

### Testing Conventions
- **Test Files**: `test_*.py` or `*_test.py`
- **Test Classes**: `Test*`
- **Test Functions**: `test_*`
- **Markers**: 
  - `@pytest.mark.unit` - Unit tests
  - `@pytest.mark.integration` - Integration tests
  - `@pytest.mark.performance` - Performance tests
  - `@pytest.mark.tdd_red` - TDD RED phase (expected to fail)
  - `@pytest.mark.tdd_green` - TDD GREEN phase (minimal implementation)
  - `@pytest.mark.tdd_refactor` - TDD REFACTOR phase (design improvement)

### Coverage Requirements
- **Minimum Coverage**: 90% (fail_under = 90)
- **Source Directory**: src/
- **Branch Coverage**: Enabled
- **Excluded**: tests/, __pycache__, venv/, site-packages/

### Quality Standards
- **TDD Enforcement**: All code changes must have tests written first
- **Phase 0 Protection**: 95% CONDITIONAL PASS status must be preserved
- **Feature Flag Control**: All new features must be feature-flag controlled
- **Backward Compatibility**: 100% Phase 0 quality inheritance required