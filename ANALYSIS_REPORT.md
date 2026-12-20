# Отчёт по статическому анализу проекта «Умный калькулятор»

**Практическое задание:** «Статический анализ кода: от обнаружения проблем до их исправления»
**Специальность:** 09.02.07 «Информационные системы и программирование»

Разделы 1–8 — этапы 1–2: настройка окружения, первичный анализ и план исправления. Разделы 9–14 — этапы 3–4: исправление кода и интеграция анализа в процесс разработки.

## 1. Исходные данные

Проект «Умный калькулятор» — консольное приложение на Python, использующее только стандартную библиотеку.

| Файл | Назначение |
|---|---|
| `smart_calculator/calculator.py` | класс `Calculator`: операция над двумя числами, история операций, расчёт выражения целиком |
| `smart_calculator/operations.py` | математические операции и вспомогательные функции |
| `smart_calculator/main.py` | точка входа: диалог с пользователем |
| `smart_calculator/requirements.txt` | зависимости проекта (внешних зависимостей нет) |

В материалы задания входил только фрагмент `calculator.py` (пункт 4). Недостающие модули `operations.py` и `main.py` восстановлены по импортам `calculator.py` (`add`, `subtract`, `multiply`, `divide`, `eval_expression`) с теми же типами преднамеренных дефектов, которые перечислены в задании: нарушения PEP 8, логические ошибки, проблемы безопасности, запахи кода, неиспользуемый код.

## 2. Окружение и инструменты (этап 1)

| Инструмент | Версия | Назначение |
|---|---|---|
| Flake8 | 7.5.0 | стиль по PEP 8 (pycodestyle), простые логические ошибки (pyflakes), сложность функций |
| Pylint | 4.2.0 | самый широкий набор проверок: стиль, дизайн, опасные конструкции; оценка 10-балльная |
| Bandit | 1.9.4 | только безопасность |
| MyPy | 2.5.0 | согласованность типов |
| Black | 26.12.0 | форматтер: приводит код к единому виду |
| autopep8 | 2.3.2 | форматтер-альтернатива, исправляет только нарушения PEP 8 |

Python 3.12.10, ОС Windows. Все инструменты установлены в виртуальное окружение проекта по методичке «Настройка среды разработки проекта»:

```bat
mkdir python-project
cd python-project
python -m venv venv
venv\Scripts\activate
pip install flake8 pylint bandit mypy black autopep8
pip freeze > requirements.txt
pylint --generate-rcfile > .pylintrc
```

Отличия от методички, вызванные работой в Windows без bash:

- команды `cat > файл << EOF` и `chmod +x` не выполнялись: конфигурационные файлы и скрипты созданы как обычные файлы;
- скрипт запуска анализа сделан в виде `analyze.py`, который работает в любой ОС; `run_analysis.sh` оставлен короткой обёрткой для Linux и macOS;
- `create_test_files.py` не понадобился: анализировался сам проект «Умный калькулятор» с преднамеренными ошибками.

## 3. Конфигурация анализаторов (этап 1)

Базовый `.pylintrc`, полученный командой `pylint --generate-rcfile`, содержит 679 строк значений по умолчанию. В проект оставлены только параметры, заданные осознанно.

| Файл | Параметр | Значение | Обоснование |
|---|---|---|---|
| `.flake8` | `max-line-length` | 100 | 79 символов PEP 8 слишком жёстко для строк с сообщениями; 100 читается без горизонтальной прокрутки |
| `.flake8` | `ignore` | E203, W503 | эти правила противоречат PEP 8 и конфликтуют с форматтером Black |
| `.flake8` | `exclude` | .git, \_\_pycache\_\_, venv, .mypy_cache | сторонний код окружения и служебные каталоги не анализируем |
| `.flake8` | `max-complexity` | 10 | цикломатическая сложность выше 10 — сигнал к разбиению функции |
| `.pylintrc` | `py-version` | 3.11 | минимальная версия Python для инструментов проекта (pylint, black, flake8 требуют не ниже 3.11) |
| `.pylintrc` | `ignore-paths` | venv | виртуальное окружение не анализируем |
| `.pylintrc` | `max-line-length` | 100 | совпадает с `.flake8`, иначе два анализатора спорят друг с другом |
| `mypy.ini` | `python_version` | 3.11 | совпадает с `py-version` в `.pylintrc` |
| `mypy.ini` | `check_untyped_defs` | True | без этого функции без аннотаций не проверяются вообще |
| `mypy.ini` | `disallow_untyped_defs` | True | все функции должны иметь аннотации — обязательное правило для нового кода |
| `mypy.ini` | `warn_unused_ignores` | True | устаревшие `# type: ignore` не должны скрывать реальные ошибки |
| `pyproject.toml` | `[tool.black] line-length` | 100 | совпадает с `.flake8`, иначе Black ломает строки иначе, чем разрешает Flake8 |

Отключения отдельных сообщений не потребовались: все срабатывания анализаторов в проекте относятся к реальным проблемам. Уровень строгости закреплён в скрипте `analyze.py`: Pylint считается проваленным при оценке ниже 9.0, Bandit — при проблемах уровня Medium и выше.

## 4. Запуск анализа (этап 2)

Анализ всего проекта и каждого модуля по отдельности:

```bat
venv\Scripts\activate
flake8 smart_calculator
pylint smart_calculator
bandit -r smart_calculator -q
mypy smart_calculator

flake8 smart_calculator\calculator.py
pylint smart_calculator\calculator.py
```

Проверка работы приложения выполнялась из папки `smart_calculator` командой `python main.py`.

## 5. Результаты первичного анализа

### 5.1. Сводка по инструментам

| Инструмент | Найдено проблем | Код выхода |
|---|---|---|
| Flake8 | 34 | 1 |
| Pylint | 34, оценка **7.04/10** | 28 |
| Bandit | 5 (High 1, Medium 1, Low 3) | 1 |
| MyPy | 16 | 1 |
| **Всего** | **89** | |

Ни один анализатор не прошёл: исходный код не готов ни к слиянию, ни к публикации.

### 5.2. Сводная таблица по типам проблем

Типы соответствуют классификации из задания.

| Тип проблемы | Что обнаружено | Инструмент |
|---|---|---|
| Стилевые (PEP 8) | E302 — 12, E305 — 1, E231 — 5, E225 — 1, E226 — 5, W293 — 5, C0303 — 5 | Flake8, Pylint |
| Оформление кода | отсутствие docstring: модуль — 3, класс — 1, функция — 15 | Pylint |
| Потенциальные логические ошибки | сравнение с `None` через `==` — 2, изменяемый аргумент по умолчанию — 1 | Flake8, Pylint |
| Безопасность | `eval` — 2, `os.system` — 1, голый `except` — 2, `assert` — 1, слабый генератор — 1, импорт `subprocess` — 1 | Pylint, Bandit, Flake8 |
| Запахи кода | слишком сложная функция — 2, файл без кодировки — 2, `elif` после `break` — 1 | Flake8, Pylint |
| Неиспользуемый код | неиспользуемый импорт — 4 | Flake8, Pylint |
| Типы | функции без аннотаций — 15, неверный тип возврата — 1 | MyPy |

### 5.3. Распределение по модулям

| Модуль | Flake8 | Pylint | Bandit | MyPy |
|---|---|---|---|---|
| `calculator.py` | 8 | 16 | 1 | 7 |
| `operations.py` | 20 | 11 | 4 | 8 |
| `main.py` | 6 | 7 | 0 | 1 |
| **Всего** | **34** | **34** | **5** | **16** |

Больше всего замечаний по стилю в `operations.py`, по дизайну и безопасности — в `main.py` и `calculator.py`.

### 5.4. Полные отчёты анализаторов

<details>
<summary>Flake8 — 34 сообщения</summary>

```text
smart_calculator\calculator.py:5:1: E302 expected 2 blank lines, found 1
smart_calculator\calculator.py:8:1: W293 blank line contains whitespace
smart_calculator\calculator.py:25:1: W293 blank line contains whitespace
smart_calculator\calculator.py:28:1: W293 blank line contains whitespace
smart_calculator\calculator.py:31:1: W293 blank line contains whitespace
smart_calculator\calculator.py:36:1: W293 blank line contains whitespace
smart_calculator\calculator.py:43:1: E302 expected 2 blank lines, found 1
smart_calculator\calculator.py:49:1: E302 expected 2 blank lines, found 1
smart_calculator\main.py:2:1: F401 'sys' imported but unused
smart_calculator\main.py:6:1: C901 'main' is too complex (15)
smart_calculator\main.py:6:1: E302 expected 2 blank lines, found 1
smart_calculator\main.py:44:27: E711 comparison to None should be 'if cond is None:'
smart_calculator\main.py:50:9: E722 do not use bare 'except'
smart_calculator\main.py:56:1: E305 expected 2 blank lines after class or function definition, found 1
smart_calculator\operations.py:5:1: F401 'subprocess' imported but unused
smart_calculator\operations.py:7:1: E302 expected 2 blank lines, found 1
smart_calculator\operations.py:7:10: E231 missing whitespace after ','
smart_calculator\operations.py:8:13: E226 missing whitespace around arithmetic operator
smart_calculator\operations.py:10:1: E302 expected 2 blank lines, found 1
smart_calculator\operations.py:10:15: E231 missing whitespace after ','
smart_calculator\operations.py:11:13: E226 missing whitespace around arithmetic operator
smart_calculator\operations.py:13:1: E302 expected 2 blank lines, found 1
smart_calculator\operations.py:13:15: E231 missing whitespace after ','
smart_calculator\operations.py:14:13: E226 missing whitespace around arithmetic operator
smart_calculator\operations.py:16:1: E302 expected 2 blank lines, found 1
smart_calculator\operations.py:16:13: E231 missing whitespace after ','
smart_calculator\operations.py:17:9: E225 missing whitespace around operator
smart_calculator\operations.py:19:13: E226 missing whitespace around arithmetic operator
smart_calculator\operations.py:21:1: E302 expected 2 blank lines, found 1
smart_calculator\operations.py:22:22: E231 missing whitespace after ','
smart_calculator\operations.py:24:1: E302 expected 2 blank lines, found 1
smart_calculator\operations.py:29:17: E226 missing whitespace around arithmetic operator
smart_calculator\operations.py:31:1: E302 expected 2 blank lines, found 1
smart_calculator\operations.py:34:1: E302 expected 2 blank lines, found 1
```

</details>

<details>
<summary>Pylint — 34 сообщения, оценка 7.04/10</summary>

```text
************* Module calculator
smart_calculator\calculator.py:8:0: C0303: Trailing whitespace (trailing-whitespace)
smart_calculator\calculator.py:25:0: C0303: Trailing whitespace (trailing-whitespace)
smart_calculator\calculator.py:28:0: C0303: Trailing whitespace (trailing-whitespace)
smart_calculator\calculator.py:31:0: C0303: Trailing whitespace (trailing-whitespace)
smart_calculator\calculator.py:36:0: C0303: Trailing whitespace (trailing-whitespace)
smart_calculator\calculator.py:1:0: C0114: Missing module docstring (missing-module-docstring)
smart_calculator\calculator.py:5:0: C0115: Missing class docstring (missing-class-docstring)
smart_calculator\calculator.py:9:4: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\calculator.py:29:4: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\calculator.py:32:4: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\calculator.py:33:13: W1514: Using open without explicitly specifying an encoding (unspecified-encoding)
smart_calculator\calculator.py:37:4: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\calculator.py:39:17: W1514: Using open without explicitly specifying an encoding (unspecified-encoding)
smart_calculator\calculator.py:43:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\calculator.py:49:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\calculator.py:50:11: W0123: Use of eval (eval-used)
************* Module main
smart_calculator\main.py:1:0: C0114: Missing module docstring (missing-module-docstring)
smart_calculator\main.py:6:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\main.py:50:8: W0702: No exception type(s) specified (bare-except)
smart_calculator\main.py:27:16: R1723: Unnecessary "elif" after "break", replace only that "elif" with "if" (no-else-break)
smart_calculator\main.py:44:19: C0121: Comparison 'result == None' should be 'result is None' (singleton-comparison)
smart_calculator\main.py:6:0: R0912: Too many branches (16/12) (too-many-branches)
smart_calculator\main.py:2:0: W0611: Unused import sys (unused-import)
************* Module operations
smart_calculator\operations.py:1:0: C0114: Missing module docstring (missing-module-docstring)
smart_calculator\operations.py:7:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:10:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:13:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:16:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:21:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:24:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:24:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
smart_calculator\operations.py:31:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:34:0: C0116: Missing function or method docstring (missing-function-docstring)
smart_calculator\operations.py:5:0: W0611: Unused import subprocess (unused-import)

------------------------------------------------------------------------------------------------------
Your code has been rated at 7.04/10 (previous run: 10.00/10, -2.96) -- below fail-under threshold (10)
```

</details>

<details>
<summary>Bandit — 5 проблем</summary>

```text
Run started:2026-12-20 14:32:53.008993+00:00

Test results:
>> Issue: [B307:blacklist] Use of possibly insecure function - consider using safer ast.literal_eval.
   Severity: Medium   Confidence: High
   CWE: CWE-78 (https://cwe.mitre.org/data/definitions/78.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/blacklists/blacklist_calls.html#b307-eval
   Location: smart_calculator\calculator.py:50:11
49	def eval_expression(expr):
50	    return eval(expr)

--------------------------------------------------
>> Issue: [B404:blacklist] Consider possible security implications associated with the subprocess module.
   Severity: Low   Confidence: High
   CWE: CWE-78 (https://cwe.mitre.org/data/definitions/78.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/blacklists/blacklist_imports.html#b404-import-subprocess
   Location: smart_calculator\operations.py:5:0
4	import random
5	import subprocess
6	

--------------------------------------------------
>> Issue: [B101:assert_used] Use of assert detected. The enclosed code will be removed when compiling to optimised byte code.
   Severity: Low   Confidence: High
   CWE: CWE-703 (https://cwe.mitre.org/data/definitions/703.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b101_assert_used.html
   Location: smart_calculator\operations.py:25:4
24	def average(numbers=[]):
25	    assert len(numbers) > 0
26	    total = 0

--------------------------------------------------
>> Issue: [B311:blacklist] Standard pseudo-random generators are not suitable for security/cryptographic purposes.
   Severity: Low   Confidence: High
   CWE: CWE-330 (https://cwe.mitre.org/data/definitions/330.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/blacklists/blacklist_calls.html#b311-random
   Location: smart_calculator\operations.py:32:11
31	def random_number():
32	    return random.random()
33	

--------------------------------------------------
>> Issue: [B605:start_process_with_a_shell] Starting a process with a shell, possible injection detected, security issue.
   Severity: High   Confidence: High
   CWE: CWE-78 (https://cwe.mitre.org/data/definitions/78.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b605_start_process_with_a_shell.html
   Location: smart_calculator\operations.py:35:4
34	def open_history(filename):
35	    os.system("notepad " + filename)

--------------------------------------------------

Code scanned:
	Total lines of code: 119
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 3
		Medium: 1
		High: 1
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 5
Files skipped (0):
```

</details>

<details>
<summary>MyPy — 16 ошибок</summary>

```text
smart_calculator\operations.py:7: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\operations.py:10: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\operations.py:13: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\operations.py:16: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\operations.py:22: error: Incompatible return value type (got "float", expected "int")  [return-value]
smart_calculator\operations.py:24: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\operations.py:31: error: Function is missing a return type annotation  [no-untyped-def]
smart_calculator\operations.py:34: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\calculator.py:6: error: Function is missing a return type annotation  [no-untyped-def]
smart_calculator\calculator.py:6: note: Use "-> None" if function does not return a value
smart_calculator\calculator.py:9: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\calculator.py:29: error: Function is missing a return type annotation  [no-untyped-def]
smart_calculator\calculator.py:29: note: Use "-> None" if function does not return a value
smart_calculator\calculator.py:32: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\calculator.py:37: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\calculator.py:43: error: Function is missing a return type annotation  [no-untyped-def]
smart_calculator\calculator.py:49: error: Function is missing a type annotation  [no-untyped-def]
smart_calculator\main.py:6: error: Function is missing a return type annotation  [no-untyped-def]
smart_calculator\main.py:6: note: Use "-> None" if function does not return a value
Found 16 errors in 3 files (checked 3 source files)
```

</details>

## 6. Классификация проблем по критичности

Критичность определена по возможному воздействию на пользователя и на безопасность приложения. Для каждой проблемы поведение проверено запуском.

| № | Где | Проблема | Кто обнаружил | Критичность | Потенциальное воздействие |
|---|---|---|---|---|---|
| 1 | `operations.py:35` | `os.system("notepad " + filename)`: команда склеивается из строк и выполняется оболочкой | Bandit B605 | Высокая | символы `&` и `\|` в имени файла выполнятся как отдельные команды — внедрение команд |
| 2 | `calculator.py:50` | `eval(expr)` исполняет любое выражение | Bandit B307, Pylint W0123 | Высокая | пользователь выполняет произвольный код; проверено: `expr __import__("os").getcwd()` напечатал путь к папке |
| 3 | `main.py:50` | голый `except:` ловит все исключения | Flake8 E722, Pylint W0702 | Высокая | нельзя выйти по Ctrl+C; при закрытом вводе бесконечный цикл — проверено: 243 356 строк «Ошибка ввода» за 4 секунды |
| 4 | `operations.py:25` | проверка ввода через `assert` | Bandit B101 | Средняя | при запуске с флагом `-O` проверка исчезает; проверено: `ZeroDivisionError` вместо понятного сообщения |
| 5 | `operations.py:17` | `divide` печатает сообщение о нуле, но всё равно делит | только запуск | Средняя | `ZeroDivisionError` при вызове `divide(1, 0)`; ни один анализатор не заметил |
| 6 | `calculator.py:33`, `:39` | файлы открываются без кодировки | Pylint W1514 | Средняя | кодировка зависит от настроек ОС: история, записанная в Windows, может не прочитаться в Linux |
| 7 | `main.py:6` | `main()`: 16 веток, сложность 15 | Pylint R0912, Flake8 C901 | Средняя | функция трудно проверяется; проверено: команда `avg` без чисел попадала не в ту ветку |
| 8 | `operations.py:24` | изменяемый аргумент `numbers=[]` | Pylint W0102 | Низкая | список создаётся один раз и может сохранить состояние между вызовами |

Коды Flake8 и Pylint по первым буквам: `E` — ошибка, `W` — предупреждение, `F` — логическая ошибка (pyflakes), `C` — соглашение, `R` — рефакторинг.

## 7. Сравнение анализаторов

| Проблема | Flake8 | Pylint | Bandit | MyPy |
|---|:---:|:---:|:---:|:---:|
| Пробелы и пустые строки (PEP 8) | + | частично | – | – |
| Отсутствие docstring | – | + | – | – |
| Неиспользуемый импорт | + | + | – | – |
| Сравнение с `None` через `==` | + | + | – | – |
| Голый `except` | + | + | – | – |
| `eval` | – | + | + | – |
| `os.system` со склейкой строк | – | – | + | – |
| `assert` для проверки ввода | – | – | + | – |
| Слабый генератор случайных чисел | – | – | + | – |
| Изменяемый аргумент по умолчанию | – | + | – | – |
| Слишком сложная функция | + | + | – | – |
| Файл без кодировки | – | + | – | – |
| Функции без аннотаций, неверный тип | – | – | – | + |
| Деление на ноль после печати сообщения | – | – | – | – |
| Неиспользуемая функция `unused_function` | – | – | – | – |

Выводы:

- **Flake8** работает быстрее всех и сразу останавливает коммит с грубыми нарушениями; проверяет стиль и простые логические ошибки, но не заглядывает в дизайн.
- **Pylint** нашёл больше всего уникальных проблем: опасные конструкции (`eval`, изменяемый аргумент), дизайн функции, кодировку файлов. Десятибалльная оценка удобна для отслеживания прогресса.
- **Bandit** единственный обнаружил `os.system` — самую опасную проблему проекта; всё, что не связано с безопасностью, он не видит. Предупреждение B404 об импорте `subprocess` низкоинформативно.
- **MyPy** нашёл несоответствие объявленного и фактического типа возврата у `power`; с включённым `disallow_untyped_defs` показал, что в проекте нет ни одной аннотированной функции.
- Инструменты дополняют друг друга, поэтому в проекте используются все четыре. Две логические ошибки не найдены ни одним: нужен ещё и запуск приложения.

## 8. План исправления

Исправления выполняются по убыванию критичности; после каждого шага анализаторы запускаются повторно, а приложение проверяется запуском.

| Шаг | Что исправляется | Сообщения анализаторов |
|---|---|---|
| 1. Безопасность | запуск Блокнота без оболочки; `eval` заменяется вычислителем по синтаксическому дереву; голый `except` заменяется обработкой конкретных исключений; `assert` заменяется явной проверкой | B605, B307, W0123, E722, W0702, B101 |
| 2. Логика | `divide` выбрасывает исключение вместо печати; калькулятор обрабатывает его и больше не дублирует проверку; `average` без изменяемого аргумента | W0102, найденное запуском |
| 3. Рефакторинг | таблица операций вместо цепочки `if/elif`; файлы открываются с явной кодировкой; разбор команды выносится из `main()`; удаляются неиспользуемая функция и импорты | R0912, C901, W1514, F401, W0611, R1723 |
| 4. Стиль и типы | форматирование Black, docstrings, аннотации типов, сравнение с `None` через `is`, исправление типа возврата `power` | остальные C, W293, E30x, E711, ошибки MyPy |


## 9. Ход исправлений (этап 3)

Исправления выполнены в порядке убывания критичности. Каждый шаг зафиксирован отдельными коммитами, после каждого шага анализаторы запускались повторно, а приложение проверялось запуском.

### 9.1. Шаг 1. Безопасность

| Проблема | Было | Стало |
|---|---|---|
| B605: команда через оболочку | `os.system("notepad " + filename)` | `subprocess.run([NOTEPAD, filename], check=False)`: Блокнот запускается по полному пути, имя файла передаётся отдельным аргументом, оболочка не используется |
| B307, W0123: `eval` | `return eval(expr)` | выражение разбирается в синтаксическое дерево и вычисляется только для чисел и арифметических операций |
| E722, W0702: голый `except` | `except:` | перехватываются только ожидаемые ошибки ввода и вычислений; `KeyboardInterrupt` и `EOFError` завершают цикл |
| B101: `assert` для проверки ввода | `assert len(numbers) > 0` | `if len(numbers) == 0: raise ValueError("Список чисел пуст")` |

После шага: Flake8 — 34, Pylint — 30 (оценка 7.79), Bandit — 1 (Low), MyPy — 19.

Проверка запуском: `expr __import__("os").getcwd()` теперь отклоняется с сообщением «Недопустимый элемент выражения: Call»; при закрытом вводе программа штатно завершается; `average([])` с флагом `-O` выдаёт понятное `ValueError`.

Проверка запуском нашла ошибку в самом исправлении: первая версия вычислителя отвергала любое выражение. Ошибка исправлена до фиксации шага.

### 9.2. Шаг 2. Логика

| Проблема | Было | Стало |
|---|---|---|
| `divide` при нулевом делителе | печатала сообщение и всё равно делила | выбрасывает `ZeroDivisionError("Division by zero!")` |
| дублирование проверки делителя | `calculate` проверял `b == 0` сам, а `divide` проверял ещё раз | проверка выполняется только в `divide`; `calculate` обрабатывает исключение |
| W0102: изменяемый аргумент | `def average(numbers=[])` | `numbers` — обязательный аргумент |

После шага: Flake8 — 34, Pylint — 29 (оценка 7.88), Bandit — 1 (Low), MyPy — 19.

### 9.3. Шаг 3. Рефакторинг

| Проблема | Было | Стало |
|---|---|---|
| R0912, C901: сложная `main()` | 16 веток в одной функции | разбор команды вынесен в функции `calculate` и `execute`; в `main()` остались только ввод, вывод и обработка ошибок |
| цепочка `if/elif` в `calculate` | пять веток с ранним `return` | таблица `OPERATIONS`: символ операции → функция |
| W1514: файл без кодировки | `open(filename, 'w')` | `open(filename, "w", encoding=ENCODING)` |
| проверка перед открытием файла | `os.path.exists(filename)`, затем `open` | файл открывается сразу, отсутствие файла обрабатывается через `FileNotFoundError` |
| неиспользуемая функция | `unused_function` | удалена вместе с импортом `os` |
| F401, W0611: неиспользуемые импорты | `import sys`, `import subprocess` | `sys` удалён; `subprocess` стал использоваться для запуска Блокнота |
| ручной цикл суммирования | `total = 0; for n in numbers: ...` | `sum(numbers)` |

После шага: Flake8 — 31, Pylint — 21 (оценка 8.28), Bandit — 1 (Low), MyPy — 20.

### 9.4. Шаг 4. Стиль и типы

- **Форматирование.** Файлы приведены к единому виду форматтером Black (`line-length = 100`). Ушли E302, E305, E231, E225, E226, W293 и C0303.
- **Документация.** Добавлены docstring модулей, класса и всех функций (C0114, C0115, C0116).
- **Типы.** Аннотированы все функции; у `power` исправлен тип возврата с `int` на `float` (15 ошибок `no-untyped-def` и одна `return-value`).
- **Сравнение с `None`.** `result == None` заменено на `result is None` (E711, C0121).
- **Понятные сообщения.** Функция `to_number` объясняет, какой именно текст не является числом; `eval_expression` переводит `SyntaxError` в `ValueError`, чтобы все ошибки выражения были одного типа.

После шага: Flake8 — 0, Pylint — 0 (оценка 10.00), Bandit — 1 (Low), MyPy — 0.

MyPy нашёл две неточности в добавленных аннотациях: функции `operator.pos` и `operator.neg` принимают один аргумент и не подходят под тип «функция с двумя аргументами», а одно имя переменной использовалось для значений разных типов. Аннотации исправлены: операции разделены на бинарные и унарные, переменные переименованы.

## 10. Итоговые метрики «до» и «после»

| Состояние кода | Flake8 | Pylint | Оценка Pylint | Bandit | MyPy |
|---|---|---|---|---|---|
| Исходный код | 34 | 34 | 7.04 | 5 (High 1, Medium 1, Low 3) | 16 |
| После шага 1 «Безопасность» | 34 | 30 | 7.79 | 1 (Low) | 19 |
| После шага 2 «Логика» | 34 | 29 | 7.88 | 1 (Low) | 19 |
| После шага 3 «Рефакторинг» | 31 | 21 | 8.28 | 1 (Low) | 20 |
| После шага 4 «Стиль и типы» | **0** | **0** | **10.00** | 1 (Low) | **0** |

Число ошибок MyPy временно росло (16 → 19 → 20), потому что исправления добавляли новые функции без аннотаций. Все аннотации добавлены на шаге 4.

Итог по инструментам:

| Инструмент | До | После |
|---|---|---|
| Flake8 | 34 замечания | 0 |
| Pylint | 34 замечания, 7.04/10 | 0 замечаний, 10.00/10 |
| Bandit | 5 проблем, из них High 1 и Medium 1 | 1 проблема Low |
| MyPy | 16 ошибок | 0 |
| Black | 3 файла требуют форматирования | замечаний нет |

<details>
<summary>Bandit после исправлений — оставшееся предупреждение</summary>

```text
Run started:2026-12-20 14:34:25.112948+00:00

Test results:
>> Issue: [B603:subprocess_without_shell_equals_true] subprocess call - check for execution of untrusted input.
   Severity: Low   Confidence: High
   CWE: CWE-78 (https://cwe.mitre.org/data/definitions/78.html)
   More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b603_subprocess_without_shell_equals_true.html
   Location: smart_calculator\operations.py:64:4
63	    # не могут стать частью команды.
64	    subprocess.run([NOTEPAD, filename], check=False)

--------------------------------------------------

Code scanned:
	Total lines of code: 198
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 1
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 1
Files skipped (0):
```

</details>

## 11. Что исправлено и что оставлено

**Исправлено:** все 89 исходных сообщений анализаторов, включая все проблемы High и Medium. Взамен `os.system` появилось одно новое предупреждение Low.

**Оставлено сознательно:**

| Что | Почему оставлено | Как оформлено |
|---|---|---|
| Bandit B603 (Low): «проверьте ввод для subprocess» | Предупреждение общее: оно появляется при любом вызове `subprocess`. Внешние данные в `open_history` не попадают — имя файла задано константой `HISTORY_FILE` | Оставлено видимым; порог CI — Medium и выше |
| Bandit B404 (Low): импорт `subprocess` | Модуль нужен для запуска Блокнота и используется безопасно | `# nosec B404` в строке импорта с обоснованием в комментарии |
| Bandit B311 (Low): слабый генератор случайных чисел | Функция `random_number` возвращает число для расчётов и не защищает никакие данные | `# nosec B311` в строке вызова с обоснованием в комментарии |

Правило работы с отключениями: `# nosec` ставится на конкретную строку с указанием кода предупреждения и причиной, а не на весь файл.

**Не найдено анализаторами, исправлено по результатам запуска:**

| Проблема | Как обнаружена | Исправление |
|---|---|---|
| `divide` делила на ноль после печати сообщения | прямой вызов `divide(1, 0)` | шаг 2 |
| бесконечный цикл при закрытом вводе и невозможность выйти по Ctrl+C | запуск с закрытым вводом | шаг 1 (как следствие замены голого `except`) |
| неиспользуемая функция `unused_function` | чтение кода; для поиска такого кода нужен отдельный инструмент (например, vulture) | удалена на шаге 3 |

## 12. Проверка сохранения функциональности

Приложение в исходном и исправленном виде запускалось на одном и том же наборе из 16 команд: четыре арифметические операции, деление на ноль, неизвестная операция, среднее, выражение, опасное выражение, история, очистка, неизвестная команда, пустой ввод, выход.

**Штатные операции дают одинаковый результат:** `2 + 3` → `5.0`, `6 * 7` → `42.0`, `7 / 2` → `3.5`, `avg 1 2 3 4` → `2.5`, `expr 2 + 2*3` → `8`, `5 / 0` → «Error: Division by zero!», история сохраняется в файл.

Отличия — только в исправленных дефектах:

| Команда | До | После |
|---|---|---|
| `avg` | «Ошибка ввода» | «Ошибка ввода: Список чисел пуст» |
| `expr __import__("os").getcwd()` | исполняет код и печатает путь | «Ошибка ввода: Недопустимый элемент выражения: Call» |
| `foo` | «Неизвестная команда» | «Ошибка ввода: Неизвестная команда» |
| пустой ввод | «Ошибка ввода» | «Ошибка ввода: list index out of range» |

Дополнительные проверки:

| Проверка | До | После |
|---|---|---|
| запуск с закрытым вводом | бесконечный цикл, процесс снят принудительно | штатный выход, код 0 |
| `divide(1, 0)` | печать сообщения и `ZeroDivisionError` | `ZeroDivisionError: Division by zero!` |
| `average([])` | `AssertionError` | `ValueError: Список чисел пуст` |
| `average([])` с флагом `-O` | `ZeroDivisionError` | `ValueError: Список чисел пуст` |
| `eval_expression("__import__('os').getcwd()")` | возвращает путь к папке | `ValueError: Недопустимый элемент выражения: Call` |
| `open_history` с именем файла `history test & echo INJECTED.txt` | в исходной версии не проверялось: команда собирается склейкой строк, и знак `&` стал бы разделителем команд | имя файла передаётся внешней программе одним аргументом, побочных команд нет |
| запуск на Linux, Python 3.11 и 3.12 | не проверялся | `2 + 3` → `5.0` (проверка в CI) |

Ограничение: сам Блокнот в проверке не запускался, чтобы не открывать окно программы на компьютере. Вместо него в `open_history` подставлена системная программа `where.exe`, принимающая один аргумент-путь, поэтому проверена передача аргумента, а не открытие файла в Блокноте.

Два изменения поведения сделаны намеренно: сообщения об ошибках теперь содержат причину, а варианты «Неизвестная команда» и «Неверный формат» объединены в одно сообщение.

## 13. Интеграция в процесс разработки (этап 4)

### 13.1. Скрипт запуска анализа

`analyze.py` — единая точка проверки: запускает Black, Flake8, Pylint, Bandit и MyPy, печатает результат каждой проверки, пишет полный отчёт `analysis_report.txt` и возвращает код выхода 1, если есть замечания. Уровень строгости задан константами: `PYLINT_FAIL_UNDER = "9.0"`, `BANDIT_MIN_SEVERITY = "-ll"` (Medium и выше).

```bat
venv\Scripts\activate
python analyze.py
```

Результат на исходном коде — замечания во всех пяти проверках, код выхода 1. На исправленном коде:

```text
Black: замечаний нет
Flake8: замечаний нет
Pylint: замечаний нет
Bandit: замечаний нет
MyPy: замечаний нет
Анализ завершен. Результаты в analysis_report.txt
```

`run_analysis.sh` — обёртка для Linux и macOS, которая вызывает тот же `analyze.py`; логика не дублируется. На машине с Windows скрипт `.sh` не запускался.

### 13.2. Конфигурация GitHub Actions

Файл `.github/workflows/static-analysis.yml` запускается при каждом push в `main` и в каждом pull request. Проверки выполняются на Python 3.11 и 3.12, в CI вызывается тот же `analyze.py`, что и при локальной проверке. Отчёт анализа сохраняется как артефакт прогона.

```yaml
# Статический анализ кода: запускается при каждом push в main и в каждом pull request.
name: Static analysis

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  static-analysis:
    runs-on: ubuntu-latest
    strategy:
      # Ошибки на одной версии Python не отменяют проверку остальных.
      fail-fast: false
      matrix:
        python-version: ["3.11", "3.12"]
    steps:
      - name: Получение кода
        uses: actions/checkout@v7

      - name: Установка Python ${{ matrix.python-version }}
        uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip

      - name: Установка анализаторов
        run: pip install -r requirements.txt

      # В CI и на компьютере разработчика код проходит одинаковые проверки:
      # скрипт analyze.py запускает Black, Flake8, Pylint, Bandit и MyPy.
      - name: Статический анализ
        run: python analyze.py

      - name: Проверка запуска приложения
        # Команда записана блоком: иначе двоеточие в "Результат: 5.0" YAML считает разделителем ключа.
        run: |
          printf '2 + 3\nq\n' | python smart_calculator/main.py | grep -q "Результат: 5.0"

      - name: Сохранение отчёта анализа
        if: always()
        uses: actions/upload-artifact@v7
        with:
          name: analysis-report-python-${{ matrix.python-version }}
          path: analysis_report.txt
```

### 13.3. Как конфигурация проверялась

Конфигурация доводилась по результатам реальных прогонов:

| Прогон | Коммит | Состояние | Итог |
|---|---|---|---|
| №1 | `91ed628` | исходный код, первая версия workflow | ошибка синтаксиса YAML: двоеточие в команде без блочной записи; ни один job не создан |
| №2 | `535c31f` | исходный код | форматирование провалено; остальные проверки не запускались; предупреждения об устаревших действиях |
| №3, №4 | `9b83822`, `d8e093c` | исходный код | провален; шаги с `continue-on-error` показаны зелёными, хотя завершились ошибкой |
| №5–№16 | разные | исходный и промежуточный код | анализ провален, отчёт анализа сохранён артефактом |
| №17 | `fd04755` | исправленный код | **успех** на Python 3.11 и 3.12: анализ, запуск приложения, сохранение отчёта |

Что изменено по итогам прогонов:

1. команда с двоеточием записана блоком — устранена ошибка YAML;
2. действия обновлены до актуальных версий (`checkout@v7`, `setup-python@v7`, `upload-artifact@v7`) — ушли предупреждения об устаревании Node.js 20;
3. от схемы «каждая проверка — отдельный шаг с `continue-on-error`» отказались: GitHub помечает такие шаги зелёными даже при ошибке. Вместо этого CI вызывает один скрипт `analyze.py`.

Проверка запуска приложения в CI (`printf '2 + 3\nq\n' | python smart_calculator/main.py`) подтверждает, что исправленный код работает на Linux, а не только на компьютере разработчика.

## 14. Рекомендации команде

1. **Держите анализаторы в окружении проекта и фиксируйте версии.** Все инструменты установлены в `venv`, версии записаны в `requirements.txt`, поэтому у каждого разработчика и в CI одинаковый результат.
2. **Одна точка проверки.** Локально и в CI запускается один и тот же `analyze.py`. Правка порога или списка проверок попадает везде сразу.
3. **Задайте пороги явно.** Оценка Pylint не ниже 9.0, проблемы Bandit уровня Medium и выше — блокирующие. Без порогов анализатор либо мешает работе, либо его перестают смотреть.
4. **Исправляйте по критичности:** безопасность и падения → логика → устройство кода → стиль. Стиль дешево исправляется форматтером в самом конце.
5. **Форматтер снимает споры о стиле.** Black исправляет автоматически то, на что Flake8 и Pylint выдали 34 замечания.
6. **Отключайте предупреждения точечно.** `# nosec` и `# noqa` — на конкретную строку, с кодом и причиной в комментарии.
7. **Не доверяйте «зелёному» шагу вслепую.** Шаг с `continue-on-error` в GitHub Actions выглядит успешным даже при ошибке — проверяйте итоговый статус и аннотации.
8. **Статический анализ не заменяет запуск.** Две логические ошибки в этом проекте не нашёл ни один анализатор, а одна ошибка была в самом исправлении.
9. **Инструменты дополняют друг друга.** Bandit нашёл опасное `os.system`, Pylint — изменяемый аргумент по умолчанию, MyPy — неверный тип возврата; ни один из них не видит всех проблем.
10. **Проверяйте конфигурацию CI прогоном.** Синтаксическая ошибка в workflow выглядит так же, как провал по делу.

## 15. Выводы

1. Настроено окружение статического анализа: виртуальное окружение, шесть инструментов с зафиксированными версиями, четыре конфигурационных файла с обоснованными параметрами.
2. Проведён первичный анализ четырьмя анализаторами: 89 сообщений, оценка Pylint 7.04/10, одна проблема High и одна Medium по безопасности. Проблемы классифицированы по критичности, результаты анализаторов сравнены между собой.
3. Код исправлен за четыре шага по убыванию критичности. Все 89 исходных сообщений устранены, оценка Pylint — 10.00/10; одно новое предупреждение Low оставлено обоснованно. Функциональность приложения сохранена и проверена на одинаковых сценариях до и после исправлений.
4. Анализ встроен в процесс разработки: скрипт `analyze.py` для локальной проверки, обёртка `run_analysis.sh`, workflow GitHub Actions с проверкой на двух версиях Python и сохранением отчёта. На исходном коде CI проваливается, на исправленном — проходит.
5. Главный результат работы — не чистый отчёт анализаторов, а найденные и исправленные дефекты, которые без анализа остались бы в коде: исполнение произвольного кода, внедрение команд и бесконечный цикл.
