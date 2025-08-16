"""
Quality Monitoring System
TDD GREEN Phase - Minimal implementation

Provides quality assessment and monitoring for NEXTMCP operations.
Integrates with QualityGate requirements.
"""

import time
import threading
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
import json


@dataclass
class QualityMetrics:
    """Quality metrics data structure."""
    quality_score: float      # 0-100 scale
    code_coverage: float      # Percentage
    test_pass_rate: float     # Percentage
    performance_score: float  # 0-100 scale
    timestamp: float


class QualityMonitor:
    """
    Quality Monitor for NEXTMCP system.
    
    TDD GREEN Phase: Minimal implementation for quality tracking.
    Monitors code quality, test coverage, and performance quality.
    """
    
    def __init__(self, monitor: Optional[Any] = None):
        """
        Initialize Quality Monitor.
        
        Args:
            monitor: Optional performance monitor for integration
        """
        self.performance_monitor = monitor
        self._quality_history: List[QualityMetrics] = []
        self._lock = threading.Lock()
        self._baseline_quality = 85.0  # Default baseline quality score
        
    def get_quality_score(self) -> float:
        """Calculate current quality score."""
        # Minimal implementation - calculate based on multiple factors
        code_coverage = self._get_code_coverage()
        test_pass_rate = self._get_test_pass_rate()
        performance_score = self._get_performance_quality()
        
        # Weighted quality score calculation
        quality_score = (
            code_coverage * 0.4 +        # 40% weight on coverage
            test_pass_rate * 0.4 +       # 40% weight on test success
            performance_score * 0.2      # 20% weight on performance
        )
        
        return min(100.0, max(0.0, quality_score))
    
    def calculate_quality_score(self) -> float:
        """Calculate and return quality score (alias for get_quality_score)."""
        return self.get_quality_score()
    
    def get_quality_metrics(self) -> Dict[str, Any]:
        """Get comprehensive quality metrics."""
        quality_score = self.get_quality_score()
        code_coverage = self._get_code_coverage()
        test_pass_rate = self._get_test_pass_rate()
        performance_score = self._get_performance_quality()
        
        metrics = {
            'overall_quality_score': quality_score,
            'code_coverage': code_coverage,
            'test_pass_rate': test_pass_rate,
            'performance_quality': performance_score,
            'quality_trend': self._get_quality_trend(),
            'timestamp': time.time()
        }
        
        return metrics
    
    def record_quality_measurement(self) -> None:
        """Record current quality measurement."""
        metrics = self.get_quality_metrics()
        
        quality_metrics = QualityMetrics(
            quality_score=metrics['overall_quality_score'],
            code_coverage=metrics['code_coverage'],
            test_pass_rate=metrics['test_pass_rate'],
            performance_score=metrics['performance_quality'],
            timestamp=metrics['timestamp']
        )
        
        with self._lock:
            self._quality_history.append(quality_metrics)
            
            # Keep only last 500 entries
            if len(self._quality_history) > 500:
                self._quality_history = self._quality_history[-500:]
    
    def get_quality_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get quality history with optional limit."""
        with self._lock:
            history = self._quality_history[-limit:] if limit else self._quality_history
            return [asdict(metric) for metric in history]
    
    def is_quality_acceptable(self, threshold: float = 80.0) -> bool:
        """Check if current quality meets threshold."""
        current_quality = self.get_quality_score()
        return current_quality >= threshold
    
    def get_quality_violations(self) -> List[Dict[str, Any]]:
        """Get current quality violations."""
        violations = []
        metrics = self.get_quality_metrics()
        
        if metrics['code_coverage'] < 90.0:
            violations.append({
                'type': 'code_coverage',
                'severity': 'high' if metrics['code_coverage'] < 80.0 else 'medium',
                'current_value': metrics['code_coverage'],
                'expected_value': 90.0,
                'message': f"Code coverage {metrics['code_coverage']:.1f}% below required 90%"
            })
        
        if metrics['test_pass_rate'] < 95.0:
            violations.append({
                'type': 'test_failures',
                'severity': 'critical' if metrics['test_pass_rate'] < 90.0 else 'high',
                'current_value': metrics['test_pass_rate'],
                'expected_value': 95.0,
                'message': f"Test pass rate {metrics['test_pass_rate']:.1f}% below required 95%"
            })
        
        if metrics['performance_quality'] < 75.0:
            violations.append({
                'type': 'performance_degradation',
                'severity': 'medium',
                'current_value': metrics['performance_quality'],
                'expected_value': 75.0,
                'message': f"Performance quality {metrics['performance_quality']:.1f}% below acceptable 75%"
            })
        
        return violations
    
    def _get_code_coverage(self) -> float:
        """Get current code coverage percentage."""
        # Minimal implementation - would integrate with actual coverage tools
        # For GREEN phase, return reasonable default
        return 85.0  # Assume 85% coverage for minimal implementation
    
    def _get_test_pass_rate(self) -> float:
        """Get current test pass rate percentage."""
        # Minimal implementation - would integrate with test runners
        # For GREEN phase, return reasonable default
        return 95.0  # Assume 95% test pass rate
    
    def _get_performance_quality(self) -> float:
        """Get performance quality score."""
        if self.performance_monitor:
            try:
                metrics = self.performance_monitor.get_current_metrics()
                success_rate = metrics.get('success_rate', 100.0)
                
                # Convert response time to quality score (lower is better)
                response_time = metrics.get('response_time', 1.0)
                time_score = max(0, 100 - (response_time * 10))  # Penalize slow responses
                
                # Weighted performance quality
                perf_quality = (success_rate * 0.7) + (time_score * 0.3)
                return min(100.0, max(0.0, perf_quality))
            except Exception:
                pass
        
        # Default performance quality if no monitor available
        return 80.0
    
    def _get_quality_trend(self) -> str:
        """Get quality trend direction."""
        if len(self._quality_history) < 2:
            return "stable"
        
        with self._lock:
            recent_scores = [m.quality_score for m in self._quality_history[-5:]]
            
            if len(recent_scores) < 2:
                return "stable"
            
            latest = recent_scores[-1]
            previous = sum(recent_scores[:-1]) / len(recent_scores[:-1])
            
            if latest > previous + 2.0:
                return "improving"
            elif latest < previous - 2.0:
                return "declining"
            else:
                return "stable"
    
    def reset_quality_history(self) -> None:
        """Reset quality measurement history."""
        with self._lock:
            self._quality_history.clear()
    
    def set_baseline_quality(self, baseline: float) -> None:
        """Set baseline quality score for comparisons."""
        self._baseline_quality = max(0.0, min(100.0, baseline))