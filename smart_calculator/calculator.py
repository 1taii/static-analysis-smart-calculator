# calculator.py
import os
from operations import add, subtract, multiply, divide

class Calculator:
    def __init__(self):
        self.history = []
    
    def calculate(self, a, b, operation):
        result = None
        if operation == '+':
            result = add(a, b)
        elif operation == '-':
            result = subtract(a, b)
        elif operation == '*':
            result = multiply(a, b)
        elif operation == '/':
            if b == 0:
                print("Error: Division by zero!")
                return None
            result = divide(a, b)
        else:
            print("Unknown operation")
            return None
        
        self.history.append(f"{a} {operation} {b} = {result}")
        return result
    
    def clear_history(self):
        self.history = []
    
    def save_history(self, filename):
        with open(filename, 'w') as f:
            for item in self.history:
                f.write(item + '\n')
    
    def load_history(self, filename):
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                self.history = [line.strip() for line in f.readlines()]

# Неиспользуемая функция
def unused_function():
    x = 1
    y = 2
    return x + y

# Потенциально опасная операция
def eval_expression(expr):
    return eval(expr)
