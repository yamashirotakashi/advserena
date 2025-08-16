"""
Baseline Measurement System
TDD GREEN Phase - Minimal implementation

Provides baseline performance measurement for ROI calculations
and performance comparison tracking.
"""

import time
import psutil
import threading
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
import json


@dataclass
class BaselineData:
    """Baseline measurement data structure."""
    serena_response_time: float
    memory_usage: float
    cpu_usage: float
    success_rate: float
    timestamp: float
    measurement_type: str  # 'baseline', 'current', 'comparison'


class BaselineMeasurement:
    """
    Baseline Measurement system for NEXTMCP.
    
    TDD GREEN Phase: Minimal implementation for baseline tracking.
    Measures Serena performance for ROI calculations.
    """
    
    def __init__(self):
        """Initialize Baseline Measurement system."""
        self._baseline_data: Optional[BaselineData] = None
        self._measurements_history: List[BaselineData] = []
        self._lock = threading.Lock()
        
    def measure_current_performance(self) -> Dict[str, Any]:
        """Measure current system performance."""
        process = psutil.Process()
        memory_info = process.memory_info()
        
        # Simulate Serena operation measurement
        start_time = time.time()
        self._simulate_serena_operation()
        end_time = time.time()
        
        response_time = end_time - start_time
        
        measurement = {
            'serena_response_time': response_time,
            'memory_usage': memory_info.rss / 1024 / 1024,  # MB
            'cpu_usage': psutil.cpu_percent(),
            'success_rate': 95.0,  # Default success rate for GREEN phase
            'timestamp': time.time()
        }
        
        return measurement
    
    def measure_serena_performance(self) -> Dict[str, Any]:
        """Measure Serena-specific performance metrics."""
        # Minimal implementation for TDD GREEN phase
        measurement = self.measure_current_performance()
        
        # Add Serena-specific metrics
        measurement.update({
            'lsp_response_time': measurement['serena_response_time'] * 0.3,  # LSP portion
            'analysis_time': measurement['serena_response_time'] * 0.5,     # Analysis portion
            'output_generation_time': measurement['serena_response_time'] * 0.2,  # Output portion
            'symbols_analyzed': 150,  # Default symbol count
            'files_processed': 5      # Default file count
        })
        
        # Record measurement
        baseline_data = BaselineData(
            serena_response_time=measurement['serena_response_time'],
            memory_usage=measurement['memory_usage'],
            cpu_usage=measurement['cpu_usage'],
            success_rate=measurement['success_rate'],
            timestamp=measurement['timestamp'],
            measurement_type='current'
        )
        
        with self._lock:
            self._measurements_history.append(baseline_data)
            
            # Keep last 100 measurements
            if len(self._measurements_history) > 100:
                self._measurements_history = self._measurements_history[-100:]
        
        return measurement
    
    def set_baseline(self, measurement: Optional[Dict[str, Any]] = None) -> None:
        """Set baseline performance measurement."""
        if measurement is None:
            measurement = self.measure_current_performance()
        
        baseline_data = BaselineData(
            serena_response_time=measurement['serena_response_time'],
            memory_usage=measurement['memory_usage'],
            cpu_usage=measurement['cpu_usage'],
            success_rate=measurement['success_rate'],
            timestamp=measurement['timestamp'],
            measurement_type='baseline'
        )
        
        with self._lock:
            self._baseline_data = baseline_data
    
    def get_baseline(self) -> Optional[Dict[str, Any]]:
        """Get current baseline measurement."""
        if self._baseline_data is None:
            return None
        
        with self._lock:
            return asdict(self._baseline_data)
    
    def get_baseline_comparison(self) -> Dict[str, Any]:
        """Compare current performance with baseline."""
        if self._baseline_data is None:
            # Auto-set baseline if not exists
            self.set_baseline()
        
        current = self.measure_current_performance()
        baseline = self.get_baseline()
        
        if baseline is None:
            return {
                'comparison_available': False,
                'message': 'No baseline data available'
            }
        
        # Calculate comparison ratios
        response_time_ratio = current['serena_response_time'] / baseline['serena_response_time']
        memory_ratio = current['memory_usage'] / baseline['memory_usage']
        
        comparison = {
            'comparison_available': True,
            'current_vs_baseline': {
                'response_time_ratio': response_time_ratio,
                'response_time_change_pct': (response_time_ratio - 1.0) * 100,
                'memory_usage_ratio': memory_ratio,
                'memory_change_pct': (memory_ratio - 1.0) * 100,
                'success_rate_diff': current['success_rate'] - baseline['success_rate']
            },
            'performance_improvement': response_time_ratio < 1.0,
            'memory_efficiency': memory_ratio < 1.0,
            'baseline_timestamp': baseline['timestamp'],
            'current_timestamp': current['timestamp']
        }
        
        return comparison
    
    def calculate_roi_metrics(self) -> Dict[str, Any]:
        """Calculate ROI-related metrics."""
        comparison = self.get_baseline_comparison()
        
        if not comparison['comparison_available']:
            return {
                'roi_available': False,
                'message': 'Cannot calculate ROI without baseline'
            }
        
        # Calculate efficiency improvements
        response_improvement = max(0, 1.0 - comparison['current_vs_baseline']['response_time_ratio'])
        memory_improvement = max(0, 1.0 - comparison['current_vs_baseline']['memory_usage_ratio'])
        
        # Simple ROI calculation (improvement percentage)
        roi_score = (response_improvement * 60 + memory_improvement * 40) * 100  # Weighted
        
        return {
            'roi_available': True,
            'roi_score_pct': roi_score,
            'response_time_improvement_pct': response_improvement * 100,
            'memory_efficiency_improvement_pct': memory_improvement * 100,
            'overall_improvement': roi_score > 0,
            'calculation_timestamp': time.time()
        }
    
    def get_measurement_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get measurement history with optional limit."""
        with self._lock:
            history = self._measurements_history[-limit:] if limit else self._measurements_history
            return [asdict(measurement) for measurement in history]
    
    def reset_baseline(self) -> None:
        """Reset baseline and measurement history."""
        with self._lock:
            self._baseline_data = None
            self._measurements_history.clear()
    
    def _simulate_serena_operation(self) -> None:
        """Simulate a Serena operation for measurement purposes."""
        # Minimal simulation for GREEN phase
        # In real implementation, this would trigger actual Serena operations
        time.sleep(0.01)  # Simulate 10ms operation
    
    def export_baseline_data(self) -> Dict[str, Any]:
        """Export all baseline data for external use."""
        with self._lock:
            return {
                'baseline': asdict(self._baseline_data) if self._baseline_data else None,
                'measurement_history': [asdict(m) for m in self._measurements_history],
                'export_timestamp': time.time()
            }
    
    def import_baseline_data(self, data: Dict[str, Any]) -> bool:
        """Import baseline data from external source."""
        try:
            with self._lock:
                if data.get('baseline'):
                    baseline_dict = data['baseline']
                    self._baseline_data = BaselineData(**baseline_dict)
                
                if data.get('measurement_history'):
                    history_list = data['measurement_history']
                    self._measurements_history = [BaselineData(**m) for m in history_list]
                
                return True
        except Exception:
            return False