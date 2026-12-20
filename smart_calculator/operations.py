"""Арифметические операции и вспомогательные функции калькулятора."""

import math
import os
import random

# Модуль нужен только для запуска Блокнота списком аргументов без оболочки.
import subprocess  # nosec B404

# Полный путь к Блокноту: запуск программы по частичному имени небезопасен (B607).
NOTEPAD = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "notepad.exe")


def add(a: float, b: float) -> float:
    """Возвращает сумму двух чисел."""
    return a + b


def subtract(a: float, b: float) -> float:
    """Возвращает разность двух чисел."""
    return a - b


def multiply(a: float, b: float) -> float:
    """Возвращает произведение двух чисел."""
    return a * b


def divide(a: float, b: float) -> float:
    """Возвращает частное двух чисел.

    При нулевом делителе выбрасывает ZeroDivisionError.
    """
    if b == 0:
        raise ZeroDivisionError("Division by zero!")
    return a / b


def power(a: float, b: float) -> float:
    """Возвращает a в степени b."""
    return math.pow(a, b)


def average(numbers: list[float]) -> float:
    """Возвращает среднее арифметическое чисел.

    Для пустого списка выбрасывает ValueError.
    """
    if not numbers:
        raise ValueError("Список чисел пуст")
    return sum(numbers) / len(numbers)


def random_number() -> float:
    """Возвращает случайное число от 0 до 1 (не для криптографии)."""
    # Число не защищает никакие данные, поэтому предупреждение о слабом генераторе неприменимо.
    return random.random()  # nosec B311


def open_history(filename: str) -> None:
    """Открывает файл истории в Блокноте."""
    # Аргументы передаются списком, оболочка не используется: символы в имени файла
    # не могут стать частью команды.
    subprocess.run([NOTEPAD, filename], check=False)
