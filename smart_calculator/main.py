"""Точка входа приложения «Умный калькулятор»."""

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


def to_number(text: str) -> float:
    """Преобразует текст в число; для нечислового текста выбрасывает ValueError."""
    try:
        return float(text)
    except ValueError as error:
        raise ValueError(f"«{text}» не является числом") from error


def calculate(calc: Calculator, tokens: list[str]) -> str:
    """Выполняет команды с числовым результатом: avg, expr и «число операция число»."""
    command, arguments = tokens[0], tokens[1:]
    if command == "avg":
        numbers = [to_number(value) for value in arguments]
        return f"Результат: {average(numbers)}"
    if command == "expr":
        return f"Результат: {eval_expression(' '.join(arguments))}"
    left, operation, right = tokens
    result = calc.calculate(to_number(left), to_number(right), operation)
    return "Ошибка вычисления" if result is None else f"Результат: {result}"


def execute(calc: Calculator, tokens: list[str]) -> str:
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
        return f"Результат: {random_number()}"
    elif command == "clear":
        calc.clear_history()
    else:
        raise ValueError("Неизвестная команда")
    return ""


def main() -> None:
    """Запускает приложение: читает команды до выхода и сохраняет историю."""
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
        except (ValueError, IndexError, ZeroDivisionError) as error:
            # Ловим только ожидаемые ошибки ввода и вычислений.
            print(f"Ошибка ввода: {error}")
    calc.save_history(HISTORY_FILE)
    print(f"История сохранена в {HISTORY_FILE}")


if __name__ == "__main__":
    main()
