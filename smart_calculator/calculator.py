# calculator.py
import ast
import operator
import os
from operations import add, subtract, multiply, divide

# Операция -> функция, которая её вычисляет.
OPERATIONS = {'+': add, '-': subtract, '*': multiply, '/': divide}

ENCODING = 'utf-8'

class Calculator:
    def __init__(self):
        self.history = []
    
    def calculate(self, a, b, operation):
        operation_function = OPERATIONS.get(operation)
        if operation_function is None:
            print("Unknown operation")
            return None
        try:
            result = operation_function(a, b)
        except ZeroDivisionError:
            print("Error: Division by zero!")
            return None
        self.history.append(f"{a} {operation} {b} = {result}")
        return result
    
    def clear_history(self):
        self.history = []
    
    def save_history(self, filename):
        # Файл закрывается автоматически, кодировка задана явно и не зависит от настроек ОС.
        with open(filename, 'w', encoding=ENCODING) as f:
            for item in self.history:
                f.write(item + '\n')
    
    def load_history(self, filename):
        if os.path.exists(filename):
            with open(filename, 'r', encoding=ENCODING) as f:
                self.history = [line.strip() for line in f.readlines()]

# Разрешённые операции синтаксического дерева: арифметика над числами.
_OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.UAdd: operator.pos, ast.USub: operator.neg}

def _evaluate(node):
    """Рекурсивно вычисляет узел синтаксического дерева разрешённого типа."""
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp):
        operands = (_evaluate(node.left), _evaluate(node.right))
    elif isinstance(node, ast.UnaryOp):
        operands = (_evaluate(node.operand),)
    else:
        raise ValueError("Недопустимый элемент выражения: " + type(node).__name__)
    operation = _OPERATORS.get(type(node.op))
    if operation is None:
        raise ValueError("Недопустимая операция: " + type(node.op).__name__)
    return operation(*operands)

def eval_expression(expr):
    """Вычисляет выражение из чисел, скобок и арифметических операций.

    В отличие от eval, не исполняет вызовы функций и обращения к именам.
    """
    return _evaluate(ast.parse(expr, mode="eval"))
