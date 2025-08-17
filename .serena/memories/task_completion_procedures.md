# Task Completion Procedures

## Pre-Task Checklist (MANDATORY)
1. **Session Start Protocol**
   - [ ] Read handover.md completely (auto-triggered by [advserena])
   - [ ] Confirm Phase 0 achievement status (95% CONDITIONAL PASS)
   - [ ] Verify current phase and task status
   - [ ] Check for any quality regressions or blockers
   - [ ] Validate continuity from previous session

2. **Implementation Preparation**
   - [ ] Identify target functionality with tests first (TDD)
   - [ ] Confirm feature flag control mechanism
   - [ ] Ensure Phase 0 quality baseline preservation
   - [ ] Plan incremental improvement approach

## During Task Execution
1. **TDD Strict Enforcement**
   - Write failing tests first (RED phase)
   - Implement minimal code to pass tests (GREEN phase)  
   - Refactor for quality improvements (REFACTOR phase)
   - Never implement without tests

2. **Quality Monitoring**
   - Continuous Phase 0 quality protection
   - Feature flag controlled implementation
   - Incremental improvement validation
   - Backward compatibility maintenance

3. **Implementation Rules**
   - Use only Serena MCP specialist tools
   - No Edit commands or non-Serena MCPs
   - Mandatory session breaks between phases
   - Document all changes in handover.md

## Post-Task Checklist (MANDATORY)
1. **Quality Assurance Execution**
   ```bash
   # Format and lint code
   black src/ tests/
   isort src/ tests/
   flake8 src/ tests/
   mypy src/
   
   # Run comprehensive tests
   python -m pytest --cov=src --cov-report=term
   python run_red_phase_tests.py  # Phase 0 protection
   
   # Verify Phase 0 integrity
   python -m pytest tests/unit/test_phase0_*.py
   ```

2. **Coverage and Performance Validation**
   ```bash
   # Check coverage meets 90% minimum
   python -m pytest --cov=src --cov-report=html --cov-fail-under=90
   
   # Performance regression check
   python -m pytest -m performance
   ```

3. **Quality Gate Execution**
   ```bash
   # Execute QualityGate audit
   [advserena:qg]
   
   # Verify Phase 0 quality preservation
   [advserena:preserve]
   ```

## Session End Protocol (MANDATORY)
1. **Documentation Updates**
   - [ ] Update handover.md with session accomplishments
   - [ ] Document any new risks, blockers, or issues
   - [ ] Record implementation decisions and rationale
   - [ ] Update next session priorities and tasks

2. **Quality Confirmation**
   - [ ] Phase 0 quality protection confirmed (no regressions)
   - [ ] All tests passing (including Phase 0 protection tests)
   - [ ] Coverage requirements met (90%+ minimum)
   - [ ] Code quality standards maintained

3. **Handover Preparation**
   - [ ] Next session starting point clearly defined
   - [ ] Current phase completion status documented
   - [ ] Implementation context preserved for continuation
   - [ ] Emergency rollback procedures validated

## Emergency Procedures
1. **Quality Regression Detected**
   - Immediately stop current implementation
   - Execute emergency rollback: `[advserena:rollback]`
   - Document regression cause in handover.md
   - Plan corrective action for next session

2. **Phase 0 Protection Failure**
   - CRITICAL: Session must be terminated immediately
   - Execute full project rollback to Phase 0 state
   - Document failure cause and prevention measures
   - Require user approval before next session continuation

3. **Feature Flag Failure**
   - Activate safe mode: disable all feature flags
   - Return to baseline Phase 0 functionality
   - Document flag failure and remediation steps
   - Test baseline functionality before proceeding

## Success Criteria Validation
- [ ] All tests pass (including Phase 0 protection)
- [ ] Code coverage ≥ 90%
- [ ] Quality standards maintained (black, isort, flake8, mypy)
- [ ] Phase 0 achievements preserved (95% CONDITIONAL PASS)
- [ ] Feature flag control verified
- [ ] Documentation updated (handover.md)
- [ ] Next session preparation completed