"""Calculator module with basic mathematical operations."""


class Calculator:
    """A simple calculator class with basic mathematical operations."""
    
    def __init__(self):
        self.last_result = None
    
    def add(self, a: float, b: float) -> float:
        """Add two numbers."""
        result = a + b
        self.last_result = result
        return result
    
    def subtract(self, a: float, b: float) -> float:
        """Subtract b from a."""
        result = a - b
        self.last_result = result
        return result
    
    def multiply(self, a: float, b: float) -> float:
        """Multiply two numbers."""
        result = a * b
        self.last_result = result
        return result
    
    def divide(self, a: float, b: float) -> float:
        """Divide a by b. Raises ValueError if b is zero."""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        result = a / b
        self.last_result = result
        return result
    
    def power(self, base: float, exponent: float) -> float:
        """Raise base to the power of exponent."""
        result = base ** exponent
        self.last_result = result
        return result
    
    def square_root(self, number: float) -> float:
        """Calculate square root. Raises ValueError for negative numbers."""
        if number < 0:
            raise ValueError("Cannot calculate square root of negative number")
        result = number ** 0.5
        self.last_result = result
        return result
