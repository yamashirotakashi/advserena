"""
Adaptive LogBuffer System
TDD GREEN Phase - Minimal implementation

Addresses the LogBuffer limitations in Serena MCP.
Provides dynamic buffer management and output pagination.
"""

from typing import List, Optional, Dict, Any
import threading
import time
from collections import deque


class AdaptiveLogBuffer:
    """
    Adaptive LogBuffer for handling large output from Serena MCP.
    
    TDD GREEN Phase: Minimal implementation to resolve LogBuffer constraints.
    Solves the 10,000 line output limitation problem.
    """
    
    def __init__(self, initial_size: int = 10000, max_size: int = 100000):
        """
        Initialize Adaptive LogBuffer.
        
        Args:
            initial_size: Starting buffer size (default: 10000)
            max_size: Maximum buffer size (default: 100000)
        """
        self.initial_size = initial_size
        self.max_size = max_size
        self.current_size = initial_size
        self._buffer = deque(maxlen=self.current_size)
        self._lock = threading.Lock()
        self._overflow_count = 0
        self._total_lines = 0
    
    def add_line(self, line: str) -> None:
        """Add a line to the buffer."""
        with self._lock:
            if len(self._buffer) >= self.current_size:
                self._handle_overflow()
            
            self._buffer.append({
                'line': line,
                'timestamp': time.time(),
                'line_number': self._total_lines
            })
            self._total_lines += 1
    
    def get_lines(self, start: int = 0, count: Optional[int] = None) -> List[str]:
        """Get lines from buffer with pagination support."""
        with self._lock:
            if count is None:
                count = len(self._buffer)
            
            result = []
            buffer_list = list(self._buffer)
            
            for i in range(start, min(start + count, len(buffer_list))):
                if i < len(buffer_list):
                    result.append(buffer_list[i]['line'])
            
            return result
    
    def get_buffer_info(self) -> Dict[str, Any]:
        """Get current buffer information."""
        with self._lock:
            return {
                'current_size': self.current_size,
                'max_size': self.max_size,
                'lines_in_buffer': len(self._buffer),
                'total_lines_processed': self._total_lines,
                'overflow_count': self._overflow_count
            }
    
    def clear_buffer(self) -> None:
        """Clear the buffer and reset counters."""
        with self._lock:
            self._buffer.clear()
            self._overflow_count = 0
            self._total_lines = 0
    
    def resize_buffer(self, new_size: int) -> bool:
        """Resize the buffer if within limits."""
        if new_size > self.max_size:
            return False
        
        with self._lock:
            # Create new buffer with new size
            old_buffer = list(self._buffer)
            self.current_size = new_size
            self._buffer = deque(maxlen=new_size)
            
            # Restore lines that fit in new buffer
            start_index = max(0, len(old_buffer) - new_size)
            for item in old_buffer[start_index:]:
                self._buffer.append(item)
        
        return True
    
    def _handle_overflow(self) -> None:
        """Handle buffer overflow by adaptive resizing."""
        self._overflow_count += 1
        
        # Try to increase buffer size if under max limit
        if self.current_size < self.max_size:
            new_size = min(self.current_size * 2, self.max_size)
            self.resize_buffer(new_size)
    
    def get_recent_lines(self, count: int = 100) -> List[str]:
        """Get the most recent lines from buffer."""
        with self._lock:
            buffer_list = list(self._buffer)
            start_index = max(0, len(buffer_list) - count)
            return [item['line'] for item in buffer_list[start_index:]]
    
    def search_lines(self, pattern: str) -> List[Dict[str, Any]]:
        """Search for lines matching a pattern."""
        with self._lock:
            results = []
            for item in self._buffer:
                if pattern.lower() in item['line'].lower():
                    results.append({
                        'line': item['line'],
                        'line_number': item['line_number'],
                        'timestamp': item['timestamp']
                    })
            return results