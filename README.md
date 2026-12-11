# Bank Widget

Проект для обработки данных о банковских операциях.

## Установка

Нужны Python 3.14 и Poetry.

1. Клонировать репозиторий:

```bash
git clone https://github.com/vladkalasnikov8005-create/PProjj.git
cd PProjj
```

2. Установить зависимости:

```bash
poetry install
```

Ставятся зависимости проекта, pytest и линтеры (flake8, mypy, black, isort).

3. Активировать окружение:

```bash
poetry shell
```

## Линтеры

```bash
flake8 .
mypy src
```

## Тесты

```bash
pytest
```

## Использование

Фильтр по статусу (по умолчанию EXECUTED):

```python
from src.processing import filter_by_state

data = [
    {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
    {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
    {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
    {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
]

print(filter_by_state(data))
print(filter_by_state(data, "CANCELED"))
```

Сортировка по дате (сначала новые):

```python
from src.processing import sort_by_date

print(sort_by_date(data))
print(sort_by_date(data, reverse=False))
```

## Модуль 13.1 — чтение операций из CSV и Excel

Данные о финансовых транзакциях теперь можно брать не только из JSON, но и из
CSV- и XLSX-файлов. Для этого добавлен отдельный модуль `src/utils.py`,
который работает через `pandas` (для Excel дополнительно нужен `openpyxl`).

### `src.utils.load_operations_from_csv(file_path)`

Читает CSV-файл с разделителем `;` в кодировке `utf-8` и возвращает список
словарей с транзакциями. Если файла нет, он пустой, битый или не содержит
строк — возвращается `[]`, исключения наружу не выбрасываются.

```python
from src.utils import load_operations_from_csv

operations = load_operations_from_csv("data/transactions.csv")
print(len(operations), operations[0]["currency_code"])
```

### `src.utils.load_operations_from_xlsx(file_path)`

Читает Excel-файл (`.xlsx`) через `pandas` и движок `openpyxl` и возвращает
список словарей той же структуры, что и CSV-функция. Ошибки чтения так же
превращаются в пустой список.

```python
from src.utils import load_operations_from_xlsx

operations = load_operations_from_xlsx("data/transactions_excel.xlsx")
print(operations[0]["description"])
```

Особенности результата:

- имена колонок приводятся к нижнему регистру и обрезаются от пробелов;
- пропуски из таблицы (`NaN`) становятся `None`;
- целые числа в колонках `id` и `amount` возвращаются как `int`, дробные суммы
  остаются `float`.

Новые зависимости (`pandas`, `openpyxl`) добавлены в `pyproject.toml`, файл
`poetry.lock` синхронизирован. Установка:

```bash
poetry install
```

Проверка модуля 13.1:

```bash
pytest --cov=src
flake8 .
isort --check-only .
mypy src
```
