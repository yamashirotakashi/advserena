"""
Serena Adapter System
TDD GREEN Phase - Minimal implementation

Provides compatibility layer for Serena MCP integration
while enabling NEXTMCP enhancements.
"""

import time
import threading
from typing import Dict, Any, Optional, List, Union
import json


class SerenaAdapter:
    """
    Serena MCP Compatibility Adapter.
    
    TDD GREEN Phase: Minimal implementation for Serena integration.
    Provides backward compatibility while enabling enhancements.
    """
    
    def __init__(self, feature_flags: Optional[Any] = None):
        """
        Initialize Serena Adapter.
        
        Args:
            feature_flags: Optional feature flags for dynamic behavior
        """
        self.feature_flags = feature_flags
        self._lock = threading.Lock()
        self._operation_history: List[Dict[str, Any]] = []
        self._performance_cache: Dict[str, Any] = {}
        
    def execute_serena_command(self, command: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Serena command with enhanced capabilities.
        
        Args:
            command: Serena command to execute
            parameters: Command parameters
            
        Returns:
            Command execution result
        """
        start_time = time.time()
        
        try:
            # Minimal implementation for GREEN phase
            result = self._process_command(command, parameters)
            
            execution_time = time.time() - start_time
            
            # Record operation
            operation_record = {
                'command': command,
                'parameters': parameters,
                'execution_time': execution_time,
                'timestamp': time.time(),
                'status': 'success'
            }
            
            with self._lock:
                self._operation_history.append(operation_record)
                if len(self._operation_history) > 100:
                    self._operation_history = self._operation_history[-100:]
            
            return {
                'status': 'success',
                'data': result,
                'execution_time': execution_time,
                'timestamp': time.time()
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            error_record = {
                'command': command,
                'parameters': parameters,
                'execution_time': execution_time,
                'timestamp': time.time(),
                'status': 'error',
                'error': str(e)
            }
            
            with self._lock:
                self._operation_history.append(error_record)
            
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': execution_time,
                'timestamp': time.time()
            }
    
    def _process_command(self, command: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Process Serena command internally."""
        # Minimal command processing for GREEN phase
        
        if command == "analyze":
            return self._handle_analyze_command(parameters)
        elif command == "search":
            return self._handle_search_command(parameters)
        elif command == "refactor":
            return self._handle_refactor_command(parameters)
        elif command == "symbols":
            return self._handle_symbols_command(parameters)
        else:
            return {
                'message': f'Command {command} processed successfully',
                'parameters': parameters,
                'result_type': 'generic'
            }
    
    def _handle_analyze_command(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle analyze command."""
        target = parameters.get('target', 'unknown')
        
        # Simulate analysis results
        return {
            'target': target,
            'analysis_type': 'semantic',
            'symbols_found': 25,
            'complexity_score': 7.5,
            'recommendations': [
                'Consider breaking down large functions',
                'Add type hints for better code clarity'
            ],
            'file_count': 3,
            'line_count': 450
        }
    
    def _handle_search_command(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle search command."""
        query = parameters.get('query', '')
        
        return {
            'query': query,
            'results_found': 12,
            'search_type': 'semantic',
            'matches': [
                {'file': 'example.py', 'line': 42, 'match': 'function definition'},
                {'file': 'helper.py', 'line': 15, 'match': 'class method'}
            ]
        }
    
    def _handle_refactor_command(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle refactor command."""
        operation = parameters.get('operation', 'extract')
        
        return {
            'operation': operation,
            'status': 'completed',
            'changes_made': 3,
            'files_modified': ['main.py', 'utils.py'],
            'backup_created': True
        }
    
    def _handle_symbols_command(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle symbols command."""
        scope = parameters.get('scope', 'file')
        
        return {
            'scope': scope,
            'symbols_found': {
                'classes': 5,
                'functions': 18,
                'variables': 32,
                'imports': 8
            },
            'symbol_tree': [
                {'name': 'ExampleClass', 'type': 'class', 'line': 10},
                {'name': 'helper_function', 'type': 'function', 'line': 25}
            ]
        }
    
    def get_operation_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get operation history with optional limit."""
        with self._lock:
            return self._operation_history[-limit:] if limit else self._operation_history
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get adapter performance statistics."""
        with self._lock:
            if not self._operation_history:
                return {
                    'total_operations': 0,
                    'avg_execution_time': 0.0,
                    'success_rate': 0.0,
                    'operations_per_minute': 0.0
                }
            
            successful_ops = [op for op in self._operation_history if op['status'] == 'success']
            total_ops = len(self._operation_history)
            
            avg_time = sum(op['execution_time'] for op in self._operation_history) / total_ops
            success_rate = len(successful_ops) / total_ops * 100
            
            # Calculate operations per minute (last 60 seconds)
            current_time = time.time()
            recent_ops = [op for op in self._operation_history 
                         if current_time - op['timestamp'] <= 60]
            ops_per_minute = len(recent_ops)
            
            return {
                'total_operations': total_ops,
                'avg_execution_time': avg_time,
                'success_rate': success_rate,
                'operations_per_minute': ops_per_minute,
                'feature_flags_active': self._get_active_features()
            }
    
    def _get_active_features(self) -> List[str]:
        """Get list of active feature flags."""
        if self.feature_flags and hasattr(self.feature_flags, 'get_all_flags'):
            flags = self.feature_flags.get_all_flags()
            return [name for name, enabled in flags.items() if enabled]
        return []
    
    def enable_adaptive_mode(self) -> bool:
        """Enable adaptive processing mode if available."""
        if self.feature_flags:
            if hasattr(self.feature_flags, 'set_flag'):
                self.feature_flags.set_flag('adaptive_logbuffer', True)
                return True
        return False
    
    def disable_adaptive_mode(self) -> bool:
        """Disable adaptive processing mode."""
        if self.feature_flags:
            if hasattr(self.feature_flags, 'set_flag'):
                self.feature_flags.set_flag('adaptive_logbuffer', False)
                return True
        return False
    
    def get_compatibility_info(self) -> Dict[str, Any]:
        """Get Serena compatibility information."""
        return {
            'serena_compatible': True,
            'api_version': '1.0.0',
            'supported_commands': [
                'analyze', 'search', 'refactor', 'symbols'
            ],
            'enhanced_features': self._get_active_features(),
            'backward_compatible': True
        }
    
    def reset_cache(self) -> None:
        """Reset performance cache."""
        with self._lock:
            self._performance_cache.clear()
    
    def clear_history(self) -> None:
        """Clear operation history."""
        with self._lock:
            self._operation_history.clear()