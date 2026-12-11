"""Утилиты для чтения финансовых операций из файлов разных форматов."""

import logging
import zipfile
from typing import Any, cast

import pandas as pd  # type: ignore[import-untyped]

logger = logging.getLogger(__name__)

Operation = dict[str, Any]

CSV_ENCODING = "utf-8"
CSV_SEPARATOR = ";"
XLSX_ENGINE = "openpyxl"

# Колонки, которые приводятся к int, если число в файле оказалось целым.
INT_COLUMNS = ("id", "amount")


def _normalize_value(column: str, value: Any) -> Any:
    """Привести отдельное значение из таблицы к удобному для Python виду.

    ``NaN`` из pandas превращается в ``None``, а целые числа, прочитанные как
    ``float`` (например, ``650703.0``), — в ``int``.

    :param column: имя колонки, к которой относится значение.
    :param value: значение из таблицы pandas.
    :return: нормализованное значение.
    """
    if value is None:
        return None
    if column in INT_COLUMNS and isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _dataframe_to_operations(dataframe: pd.DataFrame) -> list[Operation]:
    """Преобразовать таблицу pandas в список словарей с транзакциями.

    Имена колонок приводятся к нижнему регистру без лишних пробелов, чтобы
    одинаковые по смыслу файлы читались одинаково, а пропуски (``NaN``)
    становятся ``None``.

    :param dataframe: таблица, прочитанная из CSV- или XLSX-файла.
    :return: список словарей, по одному на каждую строку таблицы.
    """
    renamed = dataframe.rename(columns={column: str(column).strip().lower() for column in dataframe.columns})
    without_nan = renamed.astype(object).where(pd.notna(renamed), None)
    records = cast(list[dict[str, Any]], without_nan.to_dict(orient="records"))

    return [
        {str(column): _normalize_value(str(column), value) for column, value in record.items()} for record in records
    ]


def load_operations_from_csv(file_path: str) -> list[Operation]:
    """Прочитать финансовые операции из CSV-файла.

    Файл читается через pandas с разделителем ``;`` и кодировкой ``utf-8``.
    Исключения наружу не выбрасываются: если файла нет, он пустой или битый,
    возвращается пустой список, чтобы вызывающий код работал с данными
    единообразно.

    :param file_path: путь к CSV-файлу с операциями.
    :return: список словарей с транзакциями либо пустой список.
    """
    try:
        dataframe = pd.read_csv(file_path, sep=CSV_SEPARATOR, encoding=CSV_ENCODING)
    except FileNotFoundError:
        logger.warning("CSV-файл с операциями не найден: %s", file_path)
        return []
    except (OSError, UnicodeDecodeError, pd.errors.EmptyDataError, pd.errors.ParserError):
        logger.warning("Не удалось прочитать CSV-файл с операциями: %s", file_path)
        return []

    if dataframe.empty:
        logger.warning("CSV-файл не содержит строк с операциями: %s", file_path)
        return []

    return _dataframe_to_operations(dataframe)


def load_operations_from_xlsx(file_path: str) -> list[Operation]:
    """Прочитать финансовые операции из Excel-файла (``.xlsx``).

    Файл читается через pandas и движок ``openpyxl``. Исключения наружу не
    выбрасываются: если файла нет, он повреждён или пустой, возвращается
    пустой список.

    :param file_path: путь к XLSX-файлу с операциями.
    :return: список словарей с транзакциями либо пустой список.
    """
    try:
        dataframe = pd.read_excel(file_path, engine=XLSX_ENGINE)
    except FileNotFoundError:
        logger.warning("Excel-файл с операциями не найден: %s", file_path)
        return []
    except (OSError, ValueError, zipfile.BadZipFile):
        logger.warning("Не удалось прочитать Excel-файл с операциями: %s", file_path)
        return []

    if dataframe.empty:
        logger.warning("Excel-файл не содержит строк с операциями: %s", file_path)
        return []

    return _dataframe_to_operations(dataframe)
