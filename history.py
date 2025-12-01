"""History module for tracking calculator operations."""

from datetime import datetime
from typing import List, Dict, Any


class History:
    """Manages the history of calculator operations."""
    
    def __init__(self, max_size: int = 100):
        self.operations: List[Dict[str, Any]] = []
        self.max_size = max_size
    
    def add_operation(self, operation: str, operands: List[float], result: float):
        """Add an operation to history."""
        entry = {
            'operation': operation,
            'operands': operands,
            'result': result,
            'timestamp': datetime.now()
        }
        self.operations.append(entry)
        
        # Keep only the last max_size operations
        if len(self.operations) > self.max_size:
            self.operations = self.operations[-self.max_size:]
    
    def get_last_operations(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get the last N operations."""
        return self.operations[-count:] if count <= len(self.operations) else self.operations
    
    def clear_history(self):
        """Clear all operation history."""
        self.operations = []
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about operations."""
        if not self.operations:
            return {
                'total_operations': 0,
                'operation_types': {},
                'average_result': 0
            }
        
        operation_types = {}
        total_result = 0
        
        for op in self.operations:
            op_type = op['operation']
            operation_types[op_type] = operation_types.get(op_type, 0) + 1
            total_result += op['result']
        
        return {
            'total_operations': len(self.operations),
            'operation_types': operation_types,
            'average_result': total_result / len(self.operations)
        }
