"""
Feature Flag Management System
TDD GREEN Phase - Minimal implementation

Provides dynamic feature control for phased implementation strategy.
Based on master implementation plan requirements.
"""

from typing import Dict, Any, Optional
import json
import threading
from pathlib import Path


class FeatureFlags:
    """
    Feature Flag management for NEXTMCP phased implementation.
    
    TDD GREEN Phase: Minimal implementation to pass RED Phase tests.
    """
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize Feature Flags with default configuration."""
        self._flags = {
            # Phase 1: Adaptive LogBuffer features
            'adaptive_logbuffer': False,
            'memory_pressure_handling': False,
            'disk_spill_functionality': False,
            'backpressure_control': False,
            'performance_metrics': False,
            'concurrent_optimization': False,
            'advanced_search': False,
            'state_persistence': False,
            
            # Phase 2: LSP Hybrid features
            'lsp_hybrid': False,
            
            # Phase 3: Serena Alternative (conditional)
            'serena_alternative': False,
        }
        self._lock = threading.Lock()
        self._config_file = config_file
        
    def is_enabled(self, flag_name: str) -> bool:
        """Check if a feature flag is enabled."""
        with self._lock:
            return self._flags.get(flag_name, False)
    
    def toggle(self, flag_name: str) -> bool:
        """Toggle a feature flag and return new state."""
        with self._lock:
            if flag_name in self._flags:
                self._flags[flag_name] = not self._flags[flag_name]
                return self._flags[flag_name]
            return False
    
    def set_flag(self, flag_name: str, enabled: bool) -> None:
        """Set a specific flag to enabled/disabled state."""
        with self._lock:
            if flag_name in self._flags:
                self._flags[flag_name] = enabled
    
    def get_all_flags(self) -> Dict[str, bool]:
        """Get all feature flags and their current states."""
        with self._lock:
            return self._flags.copy()
    
    def reset_to_defaults(self) -> None:
        """Reset all flags to default (disabled) state."""
        with self._lock:
            for flag in self._flags:
                self._flags[flag] = False


class FeatureFlagManager:
    """
    Manager class for Feature Flag operations.
    
    TDD GREEN Phase: Minimal implementation for test compatibility.
    """
    
    def __init__(self):
        """Initialize Feature Flag Manager."""
        self._feature_flags = FeatureFlags()
    
    def get_flags(self) -> FeatureFlags:
        """Get the feature flags instance."""
        return self._feature_flags
    
    def enable_phase(self, phase: int) -> None:
        """Enable flags for a specific phase."""
        if phase == 1:
            # Enable all Phase 1 features
            phase1_flags = [
                'adaptive_logbuffer',
                'memory_pressure_handling',
                'disk_spill_functionality',
                'backpressure_control',
                'performance_metrics',
                'concurrent_optimization',
                'advanced_search',
                'state_persistence'
            ]
            for flag in phase1_flags:
                self._feature_flags.set_flag(flag, True)
        elif phase == 2:
            self._feature_flags.set_flag('lsp_hybrid', True)
        elif phase == 3:
            self._feature_flags.set_flag('serena_alternative', True)
    
    def disable_phase(self, phase: int) -> None:
        """Disable flags for a specific phase."""
        if phase == 1:
            # Disable all Phase 1 features
            phase1_flags = [
                'adaptive_logbuffer',
                'memory_pressure_handling',
                'disk_spill_functionality',
                'backpressure_control',
                'performance_metrics',
                'concurrent_optimization',
                'advanced_search',
                'state_persistence'
            ]
            for flag in phase1_flags:
                self._feature_flags.set_flag(flag, False)
        elif phase == 2:
            self._feature_flags.set_flag('lsp_hybrid', False)
        elif phase == 3:
            self._feature_flags.set_flag('serena_alternative', False)
    
    def get_active_phases(self) -> list:
        """Get list of currently active phases."""
        active_phases = []
        flags = self._feature_flags.get_all_flags()
        
        # Check if any Phase 1 feature is enabled
        phase1_flags = [
            'adaptive_logbuffer', 'memory_pressure_handling',
            'disk_spill_functionality', 'backpressure_control',
            'performance_metrics', 'concurrent_optimization',
            'advanced_search', 'state_persistence'
        ]
        if any(flags.get(flag, False) for flag in phase1_flags):
            active_phases.append(1)
            
        if flags.get('lsp_hybrid', False):
            active_phases.append(2)
        if flags.get('serena_alternative', False):
            active_phases.append(3)
            
        return active_phases

    
    def enable_phase1_feature(self, feature_name: str) -> bool:
        """Enable a specific Phase 1 feature."""
        phase1_features = [
            'adaptive_logbuffer', 'memory_pressure_handling',
            'disk_spill_functionality', 'backpressure_control',
            'performance_metrics', 'concurrent_optimization',
            'advanced_search', 'state_persistence'
        ]
        
        if feature_name in phase1_features:
            self._feature_flags.set_flag(feature_name, True)
            return True
        return False
    
    def get_phase1_status(self) -> Dict[str, bool]:
        """Get status of all Phase 1 features."""
        phase1_features = [
            'adaptive_logbuffer', 'memory_pressure_handling',
            'disk_spill_functionality', 'backpressure_control',
            'performance_metrics', 'concurrent_optimization',
            'advanced_search', 'state_persistence'
        ]
        
        flags = self._feature_flags.get_all_flags()
        return {feature: flags.get(feature, False) for feature in phase1_features}
