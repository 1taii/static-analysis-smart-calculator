# Умный калькулятор — статический анализ кода

Практическая работа по статическому анализу Python-кода: настройка анализаторов, разбор отчётов, исправление найденных проблем и запуск анализа в CI.

[![Static analysis](https://github.com/1taii/static-analysis-smart-calculator/actions/workflows/static-analysis.yml/badge.svg)](https://github.com/1taii/static-analysis-smart-calculator/actions/workflows/static-analysis.yml)

## Состав репозитория

| Путь | Назначение |
|---|---|
| `smart_calculator/` | приложение «Умный калькулятор»: `main.py`, `calculator.py`, `operations.py` |
| `ANALYSIS_REPORT.md` | отчёт: первичный анализ, классификация проблем, ход исправлений, метрики до и после |
| `SUMMARY.md` | краткая пояснительная записка о проделанной работе |
| `analyze.py` | запуск всех проверок: Black, Flake8, Pylint, Bandit, MyPy |
| `run_analysis.sh` | обёртка `analyze.py` для Linux и macOS |
| `.github/workflows/static-analysis.yml` | запуск анализа при каждом коммите и в каждом pull request |
| `.flake8`, `.pylintrc`, `mypy.ini`, `pyproject.toml` | конфигурация анализаторов и форматтера |
| `requirements.txt` | инструменты анализа с зафиксированными версиями |

## Запуск приложения

Нужен Python 3.11 или новее, внешние зависимости не требуются.

```bat
cd smart_calculator
python main.py
```

| Команда | Действие |
|---|---|
| `2 + 3` | операция над двумя числами: `+`, `-`, `*`, `/` |
| `avg 1 2 3` | среднее арифметическое |
| `expr 2 + 2*3` | вычислить выражение целиком |
| `rand` | случайное число от 0 до 1 |
| `hist`, `clear` | показать и очистить историю операций |
| `open` | открыть файл истории в Блокноте |
| `q` | выход |

История операций сохраняется в файл `history.txt` в текущем каталоге.

## Статический анализ

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python analyze.py
```

Скрипт печатает результат каждой проверки, записывает полный отчёт в `analysis_report.txt` и возвращает код выхода 1, если есть замечания. Уровень строгости: оценка Pylint не ниже 9.0, проблемы Bandit уровня Medium и выше — блокирующие.
