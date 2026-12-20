"""Модуль калькулятора: операции над числами, история и безопасный расчёт выражений."""

import ast
import operator
from collections.abc import Callable

from operations import add, divide, multiply, subtract

# Операция -> функция, которая её вычисляет.
OPERATIONS: dict[str, Callable[[float, float], float]] = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
}

ENCODING = "utf-8"


class Calculator:
    """Калькулятор, который запоминает выполненные операции."""

    def __init__(self) -> None:
        self.history: list[str] = []

    def calculate(self, a: float, b: float, operation: str) -> float | None:
        """Выполняет операцию над двумя числами и записывает её в историю.

        Возвращает None, если операция неизвестна или делитель равен нулю.
        """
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

    def clear_history(self) -> None:
        """Очищает историю операций."""
        self.history = []

    def save_history(self, filename: str) -> None:
        """Сохраняет историю операций в текстовый файл."""
        with open(filename, "w", encoding=ENCODING) as file:
            for item in self.history:
                file.write(item + "\n")

    def load_history(self, filename: str) -> None:
        """Загружает историю операций из файла; если файла нет, история пуста."""
        try:
            with open(filename, encoding=ENCODING) as file:
                self.history = [line.strip() for line in file]
        except FileNotFoundError:
            self.history = []


# Бинарная операция синтаксического дерева -> функция с двумя аргументами.
_BINARY_OPERATORS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

# Унарная операция синтаксического дерева -> функция с одним аргументом.
_UNARY_OPERATORS: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _evaluate(node: ast.AST) -> float:
    """Рекурсивно вычисляет узел выражения, разрешая только числа и арифметику."""
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp):
        binary_operation = _BINARY_OPERATORS.get(type(node.op))
        if binary_operation is None:
            raise ValueError(f"Недопустимая операция: {type(node.op).__name__}")
        return binary_operation(_evaluate(node.left), _evaluate(node.right))
    if isinstance(node, ast.UnaryOp):
        unary_operation = _UNARY_OPERATORS.get(type(node.op))
        if unary_operation is None:
            raise ValueError(f"Недопустимая операция: {type(node.op).__name__}")
        return unary_operation(_evaluate(node.operand))
    raise ValueError(f"Недопустимый элемент выражения: {type(node).__name__}")


def eval_expression(expr: str) -> float:
    """Вычисляет арифметическое выражение, не исполняя произвольный код.

    Разрешены числа, скобки, знаки и арифметические операции; вызовы функций,
    имена и обращения к атрибутам отвергаются. При неверном выражении
    выбрасывает ValueError.
    """
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as error:
        raise ValueError(f"Синтаксическая ошибка в выражении: {error.msg}") from error
    return _evaluate(tree)
