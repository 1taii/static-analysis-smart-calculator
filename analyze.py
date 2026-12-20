"""Запуск статического анализа проекта «Умный калькулятор».

Последовательно запускает flake8, pylint, bandit и mypy, записывает полный отчёт
в analysis_report.txt и возвращает код выхода 1, если хотя бы один анализатор
нашёл проблемы, требующие исправления. Работает в любой ОС при установленном
виртуальном окружении проекта.
"""

import os
import subprocess
import sys
from pathlib import Path

TARGET = "smart_calculator"
REPORT = "analysis_report.txt"

# Оценка Pylint, ниже которой анализ считается проваленным: незначительные
# замечания допустимы, серьёзные потери баллов — нет.
PYLINT_FAIL_UNDER = "9.0"

# Проблемы Bandit уровня Medium и High нужно исправлять, Low — обосновать или оставить.
BANDIT_MIN_SEVERITY = "-ll"

# Название анализатора -> команда запуска модулем текущего интерпретатора.
CHECKS = [
    ("Flake8", ["flake8", TARGET]),
    ("Pylint", ["pylint", f"--fail-under={PYLINT_FAIL_UNDER}", TARGET]),
    ("Bandit", ["bandit", "-r", TARGET, "-q", BANDIT_MIN_SEVERITY]),
    ("MyPy", ["mypy", TARGET]),
]


def run(command: list[str]) -> tuple[int, str]:
    """Запускает анализатор и возвращает его код выхода и текст отчёта."""
    result = subprocess.run(
        [sys.executable, "-m", *command],
        capture_output=True,
        check=False,
        text=True,
        encoding="utf-8",
        env=dict(os.environ, PYTHONIOENCODING="utf-8"),
    )
    return result.returncode, result.stdout + result.stderr


def main() -> int:
    """Запускает все анализаторы, пишет общий отчёт и возвращает код выхода."""
    os.chdir(Path(__file__).resolve().parent)
    failed = []
    sections = []
    for name, command in CHECKS:
        code, output = run(command)
        failed.append(code != 0)
        sections.append(f"=== {name} Analysis ===\n{output}")
        print(f"{name}: {'есть замечания' if code != 0 else 'замечаний нет'}")
    with open(REPORT, "w", encoding="utf-8") as file:
        file.write("\n".join(sections))
    print(f"Анализ завершен. Результаты в {REPORT}")
    return int(any(failed))


if __name__ == "__main__":
    sys.exit(main())
