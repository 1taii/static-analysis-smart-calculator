# operations.py
import math
import os
import random
import subprocess

def add(a,b):
    return a+b

def subtract(a,b):
    return a-b

def multiply(a,b):
    return a*b

def divide(a,b):
    if b==0:
        print("Division by zero!")
    return a/b

def power(a: float, b: float) -> int:
    return math.pow(a,b)

def average(numbers=[]):
    assert len(numbers) > 0
    total = 0
    for n in numbers:
        total += n
    return total/len(numbers)

def random_number():
    return random.random()

def open_history(filename):
    os.system("notepad " + filename)
