# main.py
import sys
from calculator import Calculator, eval_expression
from operations import average, open_history, random_number

def main():
    calc = Calculator()
    calc.load_history("history.txt")
    print("=== Умный калькулятор ===")
    print("Формат ввода: <число> <операция> <число>, например: 2 + 3")
    print("Дополнительные команды:")
    print("  avg <числа>      - среднее арифметическое")
    print("  expr <выражение> - вычислить выражение целиком")
    print("  rand             - случайное число от 0 до 1")
    print("  hist             - показать историю операций")
    print("  open             - открыть файл истории в Блокноте")
    print("  clear            - очистить историю")
    print("  q                - выход")
    while True:
        try:
            tokens = input("> ").split()
            if tokens[0] == "avg":
                print("Результат: " + str(average([float(x) for x in tokens[1:]])))
            elif tokens[0] == "expr":
                print("Результат: " + str(eval_expression(" ".join(tokens[1:]))))
            elif len(tokens) == 1:
                if tokens[0] == "q":
                    break
                elif tokens[0] == "hist":
                    for item in calc.history:
                        print(item)
                elif tokens[0] == "open":
                    open_history("history.txt")
                elif tokens[0] == "rand":
                    print("Результат: " + str(random_number()))
                elif tokens[0] == "clear":
                    calc.clear_history()
                else:
                    print("Неизвестная команда")
            elif len(tokens) == 3:
                a = float(tokens[0])
                b = float(tokens[2])
                result = calc.calculate(a, b, tokens[1])
                if result == None:
                    print("Ошибка вычисления")
                else:
                    print("Результат: " + str(result))
            else:
                print("Неверный формат")
        except (KeyboardInterrupt, EOFError):
            # Выход по Ctrl+C или при закрытом вводе.
            break
        except (ValueError, IndexError, ZeroDivisionError, SyntaxError) as error:
            # Ловим только ожидаемые ошибки ввода и вычислений.
            print("Ошибка ввода: " + str(error))
            continue
    calc.save_history("history.txt")
    print("История сохранена в history.txt")

if __name__ == "__main__":
    main()
