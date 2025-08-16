"""
QualityGate Adapter System
TDD GREEN Phase - Minimal implementation

Provides integration with QualityGate standards and
quality monitoring requirements.
"""

import time
import threading
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict


@dataclass
class QualityCheckResult:
    """Quality check result data structure."""
    check_name: str
    passed: bool
    score: float
    violations: List[Dict[str, Any]]
    timestamp: float


class QualityGateAdapter:
    """
    QualityGate Integration Adapter.
    
    TDD GREEN Phase: Minimal implementation for QualityGate integration.
    Provides quality gate checking and compliance monitoring.
    """
    
    def __init__(self, monitor: Optional[Any] = None):
        """
        Initialize QualityGate Adapter.
        
        Args:
            monitor: Optional quality monitor for integration
        """
        self.quality_monitor = monitor
        self._lock = threading.Lock()
        self._check_history: List[QualityCheckResult] = []
        self._quality_thresholds = {
            'code_coverage': 90.0,
            'test_pass_rate': 95.0,
            'performance_score': 75.0,
            'overall_quality': 80.0
        }
    
    def execute_quality_check(self) -> Dict[str, Any]:
        """
        Execute comprehensive quality check.
        
        Returns:
            Quality check results with pass/fail status
        """
        start_time = time.time()
        
        try:
            # Gather quality metrics
            quality_metrics = self._gather_quality_metrics()
            
            # Evaluate against thresholds
            violations = self._check_violations(quality_metrics)
            
            # Calculate overall pass/fail
            passed = len(violations) == 0
            overall_score = self._calculate_overall_score(quality_metrics)
            
            # Create result
            result = {
                'passed': passed,
                'score': overall_score,
                'violations': violations,
                'metrics': quality_metrics,
                'execution_time': time.time() - start_time,
                'timestamp': time.time(),
                'thresholds': self._quality_thresholds.copy()
            }
            
            # Record check result
            check_result = QualityCheckResult(
                check_name='comprehensive_quality_check',
                passed=passed,
                score=overall_score,
                violations=violations,
                timestamp=time.time()
            )
            
            with self._lock:
                self._check_history.append(check_result)
                if len(self._check_history) > 100:
                    self._check_history = self._check_history[-100:]
            
            return result
            
        except Exception as e:
            return {
                'passed': False,
                'score': 0.0,
                'violations': [
                    {
                        'type': 'system_error',
                        'severity': 'critical',
                        'message': f'Quality check failed: {str(e)}'
                    }
                ],
                'execution_time': time.time() - start_time,
                'timestamp': time.time(),
                'error': str(e)
            }
    
    def _gather_quality_metrics(self) -> Dict[str, Any]:
        """Gather quality metrics from monitor."""
        if self.quality_monitor and hasattr(self.quality_monitor, 'get_quality_metrics'):
            try:
                return self.quality_monitor.get_quality_metrics()
            except Exception:
                pass
        
        # Default metrics for GREEN phase
        return {
            'overall_quality_score': 85.0,
            'code_coverage': 88.0,
            'test_pass_rate': 96.0,
            'performance_quality': 78.0,
            'quality_trend': 'stable'
        }
    
    def _check_violations(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for quality violations against thresholds."""
        violations = []
        
        # Check code coverage
        coverage = metrics.get('code_coverage', 0.0)
        if coverage < self._quality_thresholds['code_coverage']:
            violations.append({
                'type': 'code_coverage',
                'severity': 'high' if coverage < 80.0 else 'medium',
                'current_value': coverage,
                'required_value': self._quality_thresholds['code_coverage'],
                'message': f'Code coverage {coverage:.1f}% below required {self._quality_thresholds["code_coverage"]:.1f}%'
            })
        
        # Check test pass rate
        test_rate = metrics.get('test_pass_rate', 0.0)
        if test_rate < self._quality_thresholds['test_pass_rate']:
            violations.append({
                'type': 'test_failures',
                'severity': 'critical' if test_rate < 90.0 else 'high',
                'current_value': test_rate,
                'required_value': self._quality_thresholds['test_pass_rate'],
                'message': f'Test pass rate {test_rate:.1f}% below required {self._quality_thresholds["test_pass_rate"]:.1f}%'
            })
        
        # Check performance score
        perf_score = metrics.get('performance_quality', 0.0)
        if perf_score < self._quality_thresholds['performance_score']:
            violations.append({
                'type': 'performance_degradation',
                'severity': 'medium',
                'current_value': perf_score,
                'required_value': self._quality_thresholds['performance_score'],
                'message': f'Performance score {perf_score:.1f}% below required {self._quality_thresholds["performance_score"]:.1f}%'
            })
        
        # Check overall quality
        overall = metrics.get('overall_quality_score', 0.0)
        if overall < self._quality_thresholds['overall_quality']:
            violations.append({
                'type': 'overall_quality',
                'severity': 'high',
                'current_value': overall,
                'required_value': self._quality_thresholds['overall_quality'],
                'message': f'Overall quality {overall:.1f}% below required {self._quality_thresholds["overall_quality"]:.1f}%'
            })
        
        return violations
    
    def _calculate_overall_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate overall quality gate score."""
        weights = {
            'code_coverage': 0.3,
            'test_pass_rate': 0.4,
            'performance_quality': 0.2,
            'overall_quality_score': 0.1
        }
        
        weighted_score = 0.0
        total_weight = 0.0
        
        for metric, weight in weights.items():
            if metric in metrics:
                weighted_score += metrics[metric] * weight
                total_weight += weight
        
        if total_weight > 0:
            return weighted_score / total_weight
        else:
            return 0.0
    
    def get_quality_gate_status(self) -> Dict[str, Any]:
        """Get current quality gate status."""
        if not self._check_history:
            return {
                'status': 'not_checked',
                'last_check': None,
                'pass_rate': 0.0,
                'trend': 'unknown'
            }
        
        with self._lock:
            recent_checks = self._check_history[-10:]
            latest_check = self._check_history[-1]
            
            passed_checks = sum(1 for check in recent_checks if check.passed)
            pass_rate = (passed_checks / len(recent_checks)) * 100
            
            # Determine trend
            if len(recent_checks) >= 3:
                recent_scores = [check.score for check in recent_checks[-3:]]
                if recent_scores[-1] > recent_scores[0]:
                    trend = 'improving'
                elif recent_scores[-1] < recent_scores[0]:
                    trend = 'declining'
                else:
                    trend = 'stable'
            else:
                trend = 'stable'
            
            return {
                'status': 'passed' if latest_check.passed else 'failed',
                'last_check': asdict(latest_check),
                'pass_rate': pass_rate,
                'trend': trend,
                'total_checks': len(self._check_history)
            }
    
    def set_quality_threshold(self, metric: str, threshold: float) -> bool:
        """Set quality threshold for a specific metric."""
        if metric in self._quality_thresholds:
            self._quality_thresholds[metric] = max(0.0, min(100.0, threshold))
            return True
        return False
    
    def get_quality_thresholds(self) -> Dict[str, float]:
        """Get current quality thresholds."""
        return self._quality_thresholds.copy()
    
    def reset_quality_gate(self) -> None:
        """Reset quality gate history and thresholds."""
        with self._lock:
            self._check_history.clear()
        
        # Reset to default thresholds
        self._quality_thresholds = {
            'code_coverage': 90.0,
            'test_pass_rate': 95.0,
            'performance_score': 75.0,
            'overall_quality': 80.0
        }
    
    def get_check_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get quality check history with optional limit."""
        with self._lock:
            history = self._check_history[-limit:] if limit else self._check_history
            return [asdict(check) for check in history]
    
    def is_gate_passing(self) -> bool:
        """Check if quality gate is currently passing."""
        if not self._check_history:
            return False
        
        with self._lock:
            return self._check_history[-1].passed
    
    def get_violation_summary(self) -> Dict[str, Any]:
        """Get summary of current violations."""
        latest_result = self.execute_quality_check()
        
        violations_by_type = {}
        violations_by_severity = {}
        
        for violation in latest_result.get('violations', []):
            v_type = violation.get('type', 'unknown')
            severity = violation.get('severity', 'unknown')
            
            violations_by_type[v_type] = violations_by_type.get(v_type, 0) + 1
            violations_by_severity[severity] = violations_by_severity.get(severity, 0) + 1
        
        return {
            'total_violations': len(latest_result.get('violations', [])),
            'by_type': violations_by_type,
            'by_severity': violations_by_severity,
            'gate_status': 'passed' if latest_result.get('passed', False) else 'failed',
            'overall_score': latest_result.get('score', 0.0)
        }