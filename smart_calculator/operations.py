# operations.py
import math
import os
import random
# subprocess используется только для запуска Блокнота списком аргументов без оболочки.
import subprocess  # nosec B404

def add(a,b):
    return a+b

def subtract(a,b):
    return a-b

def multiply(a,b):
    return a*b

def divide(a,b):
    # Проверка делителя находится в одном месте — в самой операции.
    if b==0:
        raise ZeroDivisionError("Division by zero!")
    return a/b

def power(a: float, b: float) -> int:
    return math.pow(a,b)

def average(numbers):
    # Проверка ввода обычным исключением: assert исчезает при запуске с флагом -O.
    if len(numbers) == 0:
        raise ValueError("Список чисел пуст")
    total = 0
    for n in numbers:
        total += n
    return total/len(numbers)

def random_number():
    # Число не защищает никакие данные, поэтому предупреждение о слабом генераторе неприменимо.
    return random.random()  # nosec B311

def open_history(filename):
    # Блокнот запускается по полному пути, имя файла передается отдельным аргументом:
    # оболочка не используется, поэтому символы в имени не могут стать частью команды.
    notepad = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "notepad.exe")
    subprocess.run([notepad, filename], check=False)
