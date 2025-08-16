# Session Management Guide
**Version**: 1.0  
**Last Updated**: 2025-08-15  
**Compliance Level**: CRITICAL - Zero Tolerance

## 🎯 Overview

This guide provides detailed procedures for managing development sessions in the NEXTMCP project, enforcing the 5 critical implementation rules through rigorous session management protocols.

## 📋 Table of Contents

1. [Session Start Protocol](#session-start-protocol)
2. [In-Session Management](#in-session-management) 
3. [Phase Transition Management](#phase-transition-management)
4. [Session Termination Protocol](#session-termination-protocol)
5. [Emergency Procedures](#emergency-procedures)
6. [Quality Gate Integration](#quality-gate-integration)
7. [Handover Documentation](#handover-documentation)
8. [Compliance Verification](#compliance-verification)

## 🚀 Session Start Protocol

### 1. [nextmcp] Project Switching Procedure

When switching to NEXTMCP project, the following sequence is **MANDATORY**:

```bash
# User command
[nextmcp]

# Automatic execution sequence
1. AUTO_LOAD: handover.md
2. DISPLAY: Current project status
3. VERIFY: Session continuity
4. ENFORCE: Implementation rules reminder
5. CONFIRM: Ready to proceed
```

### 2. Handover.md Auto-Loading (CRITICAL)

```markdown
# The system MUST automatically execute:
READ: /mnt/c/Users/tky99/DEV/nextmcp/handover.md
PARSE: Current phase, tasks, blockers, next priorities
DISPLAY: Session resume information
VERIFY: User acknowledgment of current state
```

### 3. Session Resume Checklist (MANDATORY)

**Before any work begins, verify:**

- [ ] **Handover Review**: Read complete handover.md from previous session
- [ ] **Phase Status**: Confirm current implementation phase and progress
- [ ] **Task Status**: Understand completed vs. pending tasks
- [ ] **Blockers**: Identify any existing issues or dependencies
- [ ] **Implementation Rules**: Acknowledge TDD + Serena-exclusive requirements
- [ ] **Quality Gates**: Check if any quality audits are pending
- [ ] **Continuity**: Verify logical continuation from previous session

### 4. Context Validation Process

```python
def validate_session_resume():
    """Mandatory validation before session work begins"""
    
    # Check handover completeness
    assert handover_document_exists(), "ERROR: handover.md missing"
    assert handover_is_current(), "ERROR: handover.md outdated"
    
    # Verify phase consistency
    current_phase = get_current_phase()
    assert phase_is_valid(current_phase), "ERROR: Invalid phase state"
    
    # Check for critical blockers
    blockers = get_active_blockers()
    if blockers:
        alert(f"CRITICAL BLOCKERS DETECTED: {blockers}")
        return False
    
    # Validate implementation rules awareness
    assert rules_acknowledged(), "ERROR: Must acknowledge 5 implementation rules"
    
    return True
```

## 💼 In-Session Management

### 1. TDD Enforcement (Rule #1)

**STRICT TEST-FIRST APPROACH REQUIRED**

```python
# Development workflow enforcement
def implement_feature(feature_name):
    # STEP 1: Write tests FIRST (MANDATORY)
    tests = write_tests_for_feature(feature_name)
    assert tests.exist(), "ERROR: Write tests before implementation"
    assert tests.fail(), "ERROR: Tests must fail initially (Red phase)"
    
    # STEP 2: Minimal implementation (Green phase)
    implementation = create_minimal_implementation(feature_name)
    assert tests.pass_with(implementation), "ERROR: Tests must pass"
    
    # STEP 3: Refactor for design compliance
    refactored = refactor_to_design_standards(implementation)
    assert tests.still_pass(refactored), "ERROR: Tests must remain passing"
    assert meets_quality_standards(refactored), "ERROR: Design compliance required"
    
    return refactored
```

**Forbidden Implementation Patterns:**

❌ **"test-passing-only"**: Writing minimal code just to make tests pass without proper implementation
❌ **"just-working"**: Creating functional code without adherence to design principles
❌ **Implementation-first**: Writing implementation before tests

### 2. Serena-Exclusive Implementation (Rule #5)

**ALL IMPLEMENTATION THROUGH SERENA ONLY**

```bash
# ALLOWED tools for implementation
✅ Serena Subagent: [serena] implement <feature>
✅ SerenaMCP: Direct Serena MCP calls
✅ Serena Analysis: [serena] analyze <code>
✅ Serena Refactor: [serena] refactor <target>

# FORBIDDEN tools (ZERO TOLERANCE)
❌ Edit commands: Edit, MultiEdit, Write
❌ Other MCPs: filesystem, memory-integration (for code changes)
❌ Direct manipulation: Any direct file modification
```

**Implementation Workflow:**

```bash
# Correct Serena-exclusive workflow
1. [serena] analyze requirements
2. [serena] design implementation approach  
3. [serena] implement tests (TDD Red phase)
4. [serena] implement minimal feature (TDD Green phase)
5. [serena] refactor for quality (TDD Refactor phase)
6. [QG] audit implementation quality
```

### 3. Continuous Compliance Monitoring

```python
class SessionComplianceMonitor:
    """Real-time session compliance tracking"""
    
    def __init__(self):
        self.tdd_violations = 0
        self.serena_violations = 0
        self.quality_violations = 0
        
    def check_implementation_attempt(self, action):
        """Monitor every implementation attempt"""
        
        if action.is_code_change():
            # Check TDD compliance
            if not action.has_tests_first():
                self.tdd_violations += 1
                raise ComplianceError("TDD VIOLATION: Write tests first")
                
            # Check Serena-exclusive use
            if not action.via_serena():
                self.serena_violations += 1
                raise ComplianceError("SERENA VIOLATION: Use Serena exclusively")
                
        # Auto-trigger quality check
        if action.is_feature_complete():
            self.trigger_quality_audit()
            
    def get_compliance_status(self):
        """Return current compliance status"""
        return {
            'tdd_compliant': self.tdd_violations == 0,
            'serena_exclusive': self.serena_violations == 0,
            'quality_compliant': self.quality_violations == 0,
            'overall_compliant': self.is_fully_compliant()
        }
```

### 4. Real-time Documentation Requirements

**During session, maintain continuous documentation:**

```markdown
# handover.md updates (real-time)
- Task progress updates after each significant step
- Decision rationale documentation  
- Issue discovery and resolution tracking
- Implementation approach and changes
- Quality metrics and compliance status
```

## 🔄 Phase Transition Management

### 1. Phase Completion Protocol

**Before declaring any phase complete:**

```bash
# Phase completion sequence (MANDATORY)
1. [QG] audit current_phase           # Quality gate audit
2. verify_all_phase_tasks_complete()  # Task completion check
3. validate_quality_metrics()         # Performance/quality validation
4. update_handover_phase_status()     # Documentation update
5. request_user_approval()            # User confirmation required
6. prepare_next_phase_setup()         # Next phase preparation
```

### 2. Inter-Phase Session Management (Rule #2)

**MANDATORY SESSION BREAKS BETWEEN PHASES**

```python
def complete_phase(current_phase):
    """Phase completion with mandatory session break"""
    
    # Step 1: Quality gate execution (MANDATORY)
    audit_result = execute_quality_gate_audit(current_phase)
    if not audit_result.passed:
        raise PhaseCompletionError("Quality gate failed - cannot complete phase")
    
    # Step 2: Handover documentation (MANDATORY)  
    update_handover_md(
        phase_completed=current_phase,
        next_phase=get_next_phase(current_phase),
        session_summary=get_session_summary()
    )
    
    # Step 3: Session termination (MANDATORY)
    terminate_current_session()
    
    # Step 4: User approval required for next phase
    next_approval = request_next_phase_approval()
    if not next_approval:
        return "Session ended - next phase requires user approval"
        
    # Next phase starts in NEW session only
    return "Phase completed - start new session for next phase"
```

### 3. Phase-Specific Quality Gates

#### Phase 0: 基盤構築
```yaml
quality_gate_phase_0:
  requirements:
    - development_environment_complete: true
    - monitoring_systems_operational: true  
    - feature_flags_implemented: true
    - baseline_measurements_taken: true
    - test_framework_ready: true
  success_criteria:
    - environment_setup_score: >= 95%
    - monitoring_coverage: >= 100%
    - rollback_capability: verified
```

#### Phase 1: LogBuffer適応的拡張
```yaml
quality_gate_phase_1:
  requirements:
    - adaptive_logbuffer_implemented: true
    - performance_tests_passing: true
    - no_regression_detected: true
    - roi_target_achieved: >= 40%
  success_criteria:
    - feature_test_coverage: >= 95%
    - performance_improvement: >= 30%
    - stability_metrics: passing
```

#### Phase 2: LSPハイブリッド導入
```yaml
quality_gate_phase_2:
  requirements:
    - lsp_hybrid_system_stable: true
    - fallback_mechanisms_tested: true
    - memory_optimization_achieved: true
    - roi_target_achieved: >= 80%
  success_criteria:
    - reliability_improvement: >= 90%
    - response_time_reduction: >= 50%
    - error_rate_reduction: >= 80%
```

#### Phase 3: Serena代替検討 (条件付き)
```yaml
quality_gate_phase_3:
  requirements:
    - alternative_evaluation_complete: true
    - migration_strategy_validated: true
    - backward_compatibility_guaranteed: true
    - roi_target_achieved: >= 120%
  success_criteria:
    - performance_superiority: proven
    - feature_parity: 100%
    - user_acceptance: >= 90%
```

## 🏁 Session Termination Protocol

### 1. Pre-Termination Checklist (MANDATORY)

```bash
# Before ending ANY session:
[ ] Execute [QG] quality audit
[ ] Update handover.md with complete status
[ ] Document all decisions and changes made  
[ ] Identify and document any new blockers
[ ] Set clear priorities for next session
[ ] Verify phase completion status
[ ] Get user approval if phase completed
```

### 2. Quality Audit Execution (Rule #2)

```python
def execute_pre_termination_quality_audit():
    """Mandatory quality audit before session end"""
    
    audit_results = {
        'tdd_compliance': check_tdd_compliance(),
        'serena_exclusive': verify_serena_only_implementation(),
        'code_quality': analyze_code_quality(),
        'test_coverage': measure_test_coverage(),
        'performance_impact': assess_performance_impact(),
        'regression_check': run_regression_tests()
    }
    
    # All audits must pass to terminate cleanly
    for check, result in audit_results.items():
        if not result.passed:
            raise SessionTerminationError(f"Quality audit failed: {check}")
            
    return audit_results
```

### 3. Handover.md Update (MANDATORY)

```markdown
# Required handover.md updates before session termination:

## Session Summary
- **Work Completed**: [Detailed list of completed tasks]
- **Decisions Made**: [All significant decisions with rationale]
- **Issues Found**: [Any problems discovered and resolution status]
- **Code Changes**: [All implementation changes via Serena]

## Next Session Setup
- **Priority Tasks**: [Top 3 tasks for next session]
- **Phase Status**: [Current phase progress and next steps]
- **Blockers**: [Any impediments for next session]
- **Prep Required**: [Any preparation needed before next session]

## Quality Status
- **TDD Compliance**: [Status and any violations]
- **Serena Compliance**: [Exclusive usage verification]
- **Quality Metrics**: [Current quality measurements]
- **Gate Status**: [Quality gate passage status]
```

### 4. Session Termination Validation

```python
def validate_session_termination():
    """Ensure session can be safely terminated"""
    
    # Check handover completeness
    handover = load_handover_document()
    assert handover.is_complete(), "ERROR: Incomplete handover documentation"
    assert handover.has_next_session_plan(), "ERROR: Next session plan missing"
    
    # Verify quality audit completion
    assert quality_audit_completed(), "ERROR: Quality audit required before termination"
    
    # Check for critical uncommitted work
    uncommitted = get_uncommitted_work()
    if uncommitted:
        warn(f"Uncommitted work detected: {uncommitted}")
        assert user_confirms_uncommitted_work(), "ERROR: Resolve uncommitted work"
    
    # Phase completion check
    if phase_appears_complete():
        assert user_approved_phase_completion(), "ERROR: Phase completion needs approval"
        
    return True
```

## 🚨 Emergency Procedures

### 1. Rule Violation Response

```python
def handle_rule_violation(violation_type, severity):
    """Immediate response to implementation rule violations"""
    
    if severity == "CRITICAL":
        # Immediate session termination
        emergency_session_termination()
        rollback_to_last_compliant_state()
        log_violation_incident(violation_type)
        
    elif severity == "HIGH":  
        # Warning and correction required
        display_violation_warning(violation_type)
        require_immediate_correction()
        
    elif severity == "MEDIUM":
        # Log and monitor
        log_violation_warning(violation_type)
        increase_monitoring_level()
```

### 2. Emergency Rollback Procedures

```bash
# 1-Command Rollback (per implementation rule)
[rollback] feature    # Rollback last feature implementation
[rollback] phase      # Rollback entire current phase  
[rollback] session    # Rollback entire current session
[rollback] emergency  # Emergency full project rollback

# Feature Flag Emergency Disable
[flags] disable all   # Disable all experimental features
[flags] safe_mode     # Enable only stable features
[flags] baseline      # Return to baseline configuration
```

### 3. Crisis Management Protocol

```yaml
crisis_levels:
  LEVEL_1_WARNING:
    - Single rule violation detected
    - Immediate correction required
    - Continued monitoring
    
  LEVEL_2_VIOLATION:
    - Multiple rule violations
    - Session pause required
    - Quality audit mandatory
    
  LEVEL_3_CRISIS:
    - Critical system instability
    - Immediate session termination
    - Full rollback to stable state
    
  LEVEL_4_EMERGENCY:
    - Project integrity at risk
    - Complete project rollback
    - Full audit and review required
```

## 🛡️ Quality Gate Integration

### 1. [QG] Subagent Integration

```python
class QualityGateIntegration:
    """Integration with QualityGate subagent for session management"""
    
    def execute_session_quality_check(self):
        """Comprehensive quality check for session management"""
        
        # TDD Compliance Check
        tdd_status = self.check_tdd_compliance()
        
        # Serena Exclusive Check  
        serena_status = self.check_serena_exclusive_usage()
        
        # Phase Management Check
        phase_status = self.check_phase_management_compliance()
        
        # Documentation Check
        doc_status = self.check_documentation_completeness()
        
        # Overall compliance assessment
        overall_status = self.assess_overall_compliance([
            tdd_status, serena_status, phase_status, doc_status
        ])
        
        return overall_status
        
    def generate_quality_report(self):
        """Generate comprehensive quality report"""
        return {
            'session_compliance': self.get_session_compliance(),
            'implementation_quality': self.get_implementation_quality(),
            'documentation_quality': self.get_documentation_quality(),
            'risk_assessment': self.get_risk_assessment(),
            'recommendations': self.get_recommendations()
        }
```

### 2. Automated Quality Monitoring

```bash
# Continuous quality monitoring during session
MONITOR: TDD compliance (real-time)
MONITOR: Serena-exclusive usage (every action)  
MONITOR: Phase progression (milestone-based)
MONITOR: Documentation quality (continuous)

# Alert triggers
ALERT: Rule violation detected
ALERT: Quality threshold breach
ALERT: Phase gate failure
ALERT: Documentation gaps
```

### 3. Quality Gate Reporting

```markdown
# Session Quality Report (generated by [QG] audit)

## Compliance Status
- **TDD Adherence**: ✅/❌ [Details]
- **Serena Exclusive**: ✅/❌ [Details]  
- **Phase Management**: ✅/❌ [Details]
- **Documentation**: ✅/❌ [Details]

## Quality Metrics
- **Test Coverage**: XX%
- **Code Quality Score**: XX/100
- **Performance Impact**: XX% change
- **Regression Status**: ✅/❌

## Recommendations
- [Specific improvement recommendations]
- [Risk mitigation suggestions]
- [Next session preparations]
```

## 📖 Handover Documentation

### 1. Documentation Standards

**handover.md must contain:**

```markdown
# REQUIRED SECTIONS (all mandatory)

## Current Project Status
- Implementation phase and progress
- Completed vs. pending tasks
- Current blockers and issues

## Next Session Priorities  
- Immediate actions required
- Phase-specific next steps
- Implementation rule compliance status

## Technical Progress
- Code changes made (via Serena only)
- Test coverage achieved
- Quality metrics current state

## Session Handover Protocol
- Pre-session checklist completion
- Post-session checklist completion  
- Critical enforcement points

## Quality Metrics
- TDD compliance status
- Serena-exclusive verification
- Quality gate passage status
```

### 2. Documentation Quality Verification

```python
def verify_handover_documentation():
    """Ensure handover.md meets quality standards"""
    
    handover = load_handover_document()
    
    # Check required sections
    required_sections = [
        'current_project_status',
        'next_session_priorities', 
        'technical_progress',
        'session_handover_protocol',
        'quality_metrics'
    ]
    
    for section in required_sections:
        assert handover.has_section(section), f"Missing required section: {section}"
        assert handover.section_is_complete(section), f"Incomplete section: {section}"
    
    # Check content quality
    assert handover.has_specific_next_actions(), "Next actions must be specific"
    assert handover.has_current_phase_status(), "Phase status must be current"
    assert handover.has_quality_compliance_status(), "Quality status required"
    
    return True
```

### 3. Automated Documentation Updates

```python
class HandoverAutomation:
    """Automated handover documentation management"""
    
    def auto_update_progress(self, task_completed):
        """Automatically update task progress"""
        handover = load_handover_document()
        handover.mark_task_completed(task_completed)
        handover.update_phase_progress()
        handover.save()
        
    def auto_log_decision(self, decision, rationale):
        """Automatically log decisions made"""
        handover = load_handover_document()
        handover.add_decision_log(decision, rationale)
        handover.save()
        
    def auto_update_quality_status(self, quality_check_result):
        """Automatically update quality status"""
        handover = load_handover_document()
        handover.update_quality_metrics(quality_check_result)
        handover.save()
```

## ✅ Compliance Verification

### 1. Session Compliance Checklist

```yaml
pre_session_compliance:
  - handover_md_loaded: required
  - previous_state_understood: required
  - current_phase_confirmed: required
  - implementation_rules_acknowledged: required
  - blockers_identified: required

in_session_compliance:
  - tdd_approach_followed: continuous
  - serena_exclusive_usage: continuous
  - quality_monitoring_active: continuous
  - documentation_maintained: continuous

post_session_compliance:
  - quality_audit_executed: required
  - handover_md_updated: required
  - next_priorities_defined: required
  - phase_status_documented: required
  - user_approval_obtained: conditional
```

### 2. Automated Compliance Verification

```python
class ComplianceVerifier:
    """Automated compliance verification system"""
    
    def verify_session_start_compliance(self):
        """Verify session started correctly"""
        checks = [
            self.verify_handover_loaded(),
            self.verify_phase_continuity(),  
            self.verify_rules_acknowledged(),
            self.verify_no_critical_blockers()
        ]
        return all(checks)
        
    def verify_session_end_compliance(self):
        """Verify session can end safely"""
        checks = [
            self.verify_quality_audit_completed(),
            self.verify_handover_updated(),
            self.verify_next_session_planned(),
            self.verify_phase_status_clear()
        ]
        return all(checks)
        
    def generate_compliance_report(self):
        """Generate compliance verification report"""
        return {
            'session_start_compliance': self.verify_session_start_compliance(),
            'ongoing_compliance': self.verify_ongoing_compliance(),
            'session_end_compliance': self.verify_session_end_compliance(),
            'overall_compliance_score': self.calculate_compliance_score()
        }
```

### 3. Compliance Violation Tracking

```python
class ViolationTracker:
    """Track and manage compliance violations"""
    
    def __init__(self):
        self.violations = []
        self.violation_categories = [
            'TDD_VIOLATION',
            'SERENA_VIOLATION',
            'PHASE_VIOLATION', 
            'DOCUMENTATION_VIOLATION',
            'QUALITY_GATE_VIOLATION'
        ]
    
    def log_violation(self, violation_type, severity, details):
        """Log compliance violation"""
        violation = {
            'timestamp': get_current_timestamp(),
            'type': violation_type,
            'severity': severity,
            'details': details,
            'session_id': get_current_session_id(),
            'phase': get_current_phase()
        }
        self.violations.append(violation)
        
        # Immediate response based on severity
        if severity == 'CRITICAL':
            self.handle_critical_violation(violation)
        elif severity == 'HIGH':
            self.handle_high_violation(violation)
            
    def get_violation_summary(self):
        """Get summary of all violations"""
        return {
            'total_violations': len(self.violations),
            'critical_violations': len([v for v in self.violations if v['severity'] == 'CRITICAL']),
            'recent_violations': self.get_recent_violations(),
            'violation_trends': self.analyze_violation_trends()
        }
```

---

## 🎯 Quick Reference

### Essential Commands
```bash
[nextmcp]             # Start session with auto-handover load
[QG] audit            # Execute quality gate audit  
[serena] implement    # Serena-exclusive implementation
[phase] complete      # Complete current phase
[handover] update     # Update handover documentation
[rollback] emergency  # Emergency rollback
```

### Critical Checkpoints
- ✅ **Session Start**: handover.md loaded, rules acknowledged
- ✅ **Implementation**: TDD + Serena-exclusive enforced
- ✅ **Phase End**: Quality audit + handover update + user approval
- ✅ **Session End**: Quality audit + documentation complete

### Zero Tolerance Rules
1. **NO implementation without tests first**
2. **NO Edit commands or non-Serena tools**  
3. **NO phase progression without quality gates**
4. **NO session termination without handover updates**
5. **NO new sessions without reading handover completely**

---

**COMPLIANCE LEVEL**: CRITICAL - All procedures in this guide are **MANDATORY** and enforced with **ZERO TOLERANCE** for violations.