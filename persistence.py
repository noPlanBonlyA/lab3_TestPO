"""Persistence module for saving and loading calculator history."""

import json
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path


class HistoryPersistence:
    """Handles saving and loading calculator history to/from JSON files."""
    
    def __init__(self, filepath: str = "calculator_history.json"):
        self.filepath = filepath
    
    def save_history(self, operations: List[Dict[str, Any]]) -> bool:
        """Save operations history to a JSON file."""
        try:
            # Convert datetime objects to strings
            serializable_ops = []
            for op in operations:
                op_copy = op.copy()
                if 'timestamp' in op_copy and isinstance(op_copy['timestamp'], datetime):
                    op_copy['timestamp'] = op_copy['timestamp'].isoformat()
                serializable_ops.append(op_copy)
            
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(serializable_ops, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving history: {e}")
            return False
    
    def load_history(self) -> List[Dict[str, Any]]:
        """Load operations history from a JSON file."""
        try:
            if not Path(self.filepath).exists():
                return []
            
            with open(self.filepath, 'r', encoding='utf-8') as f:
                operations = json.load(f)
            
            # Convert timestamp strings back to datetime objects
            for op in operations:
                if 'timestamp' in op and isinstance(op['timestamp'], str):
                    op['timestamp'] = datetime.fromisoformat(op['timestamp'])
            
            return operations
        except Exception as e:
            print(f"Error loading history: {e}")
            return []
