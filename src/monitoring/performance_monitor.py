"""
Performance Monitoring System
TDD GREEN Phase - Minimal implementation

Provides real-time performance tracking and metrics collection
for Serena MCP operations.
"""

import time
import psutil
import threading
from typing import Dict, Any, Optional, List, ContextManager
from contextlib import contextmanager
import json
from dataclasses import dataclass, asdict


@dataclass
class PerformanceMetrics:
    """Performance metrics data structure."""
    response_time: float
    memory_usage: float  # MB
    cpu_usage: float     # Percentage
    success_rate: float  # Percentage
    timestamp: float


class PerformanceMonitor:
    """
    Performance Monitor for NEXTMCP system.
    
    TDD GREEN Phase: Minimal implementation for monitoring requirements.
    Tracks response time, memory usage, and success rates.
    """
    
    def __init__(self, feature_flags: Optional[Any] = None):
        """
        Initialize Performance Monitor.
        
        Args:
            feature_flags: Optional feature flags for integration
        """
        self.feature_flags = feature_flags
        self._metrics_history: List[PerformanceMetrics] = []
        self._lock = threading.Lock()
        self._current_operations = 0
        self._successful_operations = 0
        self._failed_operations = 0
        
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current system performance metrics."""
        process = psutil.Process()
        memory_info = process.memory_info()
        
        metrics = {
            'response_time': self._get_average_response_time(),
            'memory_usage': memory_info.rss / 1024 / 1024,  # Convert to MB
            'cpu_usage': psutil.cpu_percent(),
            'success_rate': self._calculate_success_rate(),
            'timestamp': time.time()
        }
        
        # Add feature flag information if available
        if self.feature_flags:
            metrics['active_features'] = []
            if hasattr(self.feature_flags, 'get_all_flags'):
                flags = self.feature_flags.get_all_flags()
                for flag_name, enabled in flags.items():
                    if enabled:
                        metrics['active_features'].append(flag_name)
        
        return metrics
    
    def get_metrics_with_flags(self) -> Dict[str, Any]:
        """Get metrics including feature flag information."""
        return self.get_current_metrics()
    
    @contextmanager
    def monitor_execution(self):
        """Context manager for monitoring execution time."""
        start_time = time.time()
        self._current_operations += 1
        
        try:
            yield
            self._successful_operations += 1
        except Exception:
            self._failed_operations += 1
            raise
        finally:
            end_time = time.time()
            execution_time = end_time - start_time
            self._record_execution_time(execution_time)
    
    def record_operation_success(self) -> None:
        """Record a successful operation."""
        with self._lock:
            self._successful_operations += 1
    
    def record_operation_failure(self) -> None:
        """Record a failed operation."""
        with self._lock:
            self._failed_operations += 1
    
    def log_performance_data(self) -> None:
        """Log current performance data."""
        metrics = self.get_current_metrics()
        
        # Convert to PerformanceMetrics object and store
        perf_metrics = PerformanceMetrics(
            response_time=metrics['response_time'],
            memory_usage=metrics['memory_usage'], 
            cpu_usage=metrics['cpu_usage'],
            success_rate=metrics['success_rate'],
            timestamp=metrics['timestamp']
        )
        
        with self._lock:
            self._metrics_history.append(perf_metrics)
            
            # Keep only last 1000 entries to prevent memory growth
            if len(self._metrics_history) > 1000:
                self._metrics_history = self._metrics_history[-1000:]
    
    def get_performance_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get performance history with optional limit."""
        with self._lock:
            history = self._metrics_history[-limit:] if limit else self._metrics_history
            return [asdict(metric) for metric in history]
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary statistics."""
        if not self._metrics_history:
            return {
                'avg_response_time': 0.0,
                'avg_memory_usage': 0.0,
                'avg_cpu_usage': 0.0,
                'overall_success_rate': 0.0,
                'total_operations': 0
            }
        
        with self._lock:
            response_times = [m.response_time for m in self._metrics_history]
            memory_usages = [m.memory_usage for m in self._metrics_history]
            cpu_usages = [m.cpu_usage for m in self._metrics_history]
            
            return {
                'avg_response_time': sum(response_times) / len(response_times),
                'avg_memory_usage': sum(memory_usages) / len(memory_usages),
                'avg_cpu_usage': sum(cpu_usages) / len(cpu_usages),
                'overall_success_rate': self._calculate_success_rate(),
                'total_operations': self._current_operations
            }
    
    def _get_average_response_time(self) -> float:
        """Calculate average response time from recent operations."""
        if not self._metrics_history:
            return 0.0
        
        recent_metrics = self._metrics_history[-10:]  # Last 10 operations
        if not recent_metrics:
            return 0.0
        
        total_time = sum(m.response_time for m in recent_metrics)
        return total_time / len(recent_metrics)
    
    def _calculate_success_rate(self) -> float:
        """Calculate current success rate."""
        total_operations = self._successful_operations + self._failed_operations
        if total_operations == 0:
            return 100.0
        
        return (self._successful_operations / total_operations) * 100.0
    
    def _record_execution_time(self, execution_time: float) -> None:
        """Record execution time for an operation."""
        current_metrics = self.get_current_metrics()
        current_metrics['response_time'] = execution_time
        
        perf_metrics = PerformanceMetrics(
            response_time=execution_time,
            memory_usage=current_metrics['memory_usage'],
            cpu_usage=current_metrics['cpu_usage'], 
            success_rate=current_metrics['success_rate'],
            timestamp=time.time()
        )
        
        with self._lock:
            self._metrics_history.append(perf_metrics)
    
    def reset_metrics(self) -> None:
        """Reset all performance metrics."""
        with self._lock:
            self._metrics_history.clear()
            self._current_operations = 0
            self._successful_operations = 0
            self._failed_operations = 0