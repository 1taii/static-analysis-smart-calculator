# main.py
from calculator import Calculator, eval_expression
from operations import average, open_history, random_number

HISTORY_FILE = "history.txt"

HELP_TEXT = """=== Умный калькулятор ===
Формат ввода: <число> <операция> <число>, например: 2 + 3
Дополнительные команды:
  avg <числа>      - среднее арифметическое
  expr <выражение> - вычислить выражение целиком
  rand             - случайное число от 0 до 1
  hist             - показать историю операций
  open             - открыть файл истории в Блокноте
  clear            - очистить историю
  q                - выход
"""

def calculate(calc, tokens):
    """Выполняет команды с числовым результатом: avg, expr и «число операция число»."""
    command, arguments = tokens[0], tokens[1:]
    if command == "avg":
        return "Результат: " + str(average([float(x) for x in arguments]))
    if command == "expr":
        return "Результат: " + str(eval_expression(" ".join(arguments)))
    left, operation, right = tokens
    result = calc.calculate(float(left), float(right), operation)
    return "Ошибка вычисления" if result is None else "Результат: " + str(result)

def execute(calc, tokens):
    """Выполняет одну команду и возвращает текст результата.

    Пустая строка означает, что выводить нечего.
    """
    command, arguments = tokens[0], tokens[1:]
    if command in ("avg", "expr") or len(tokens) == 3:
        return calculate(calc, tokens)
    if arguments:
        raise ValueError("Неизвестная команда")
    if command == "hist":
        return "\n".join(calc.history)
    if command == "open":
        open_history(HISTORY_FILE)
    elif command == "rand":
        return "Результат: " + str(random_number())
    elif command == "clear":
        calc.clear_history()
    else:
        raise ValueError("Неизвестная команда")
    return ""

def main():
    calc = Calculator()
    calc.load_history(HISTORY_FILE)
    print(HELP_TEXT, end="")
    while True:
        try:
            tokens = input("> ").split()
            if len(tokens) == 1 and tokens[0] == "q":
                break
            answer = execute(calc, tokens)
            if answer:
                print(answer)
        except (KeyboardInterrupt, EOFError):
            # Выход по Ctrl+C или при закрытом вводе.
            break
        except (ValueError, IndexError, ZeroDivisionError, SyntaxError) as error:
            # Ловим только ожидаемые ошибки ввода и вычислений.
            print("Ошибка ввода: " + str(error))
    calc.save_history(HISTORY_FILE)
    print("История сохранена в " + HISTORY_FILE)

if __name__ == "__main__":
    main()
