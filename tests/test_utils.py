import inspect
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd
import pytest

from src.utils import (
    _normalize_value,
    load_operations_from_csv,
    load_operations_from_xlsx,
)

DATA_DIR = Path(__file__).parent.parent / "data"
CSV_FILE = str(DATA_DIR / "transactions.csv")
XLSX_FILE = str(DATA_DIR / "transactions_excel.xlsx")

# Чтение файлов идёт через pandas, поэтому в тестах подменяются read_csv/read_excel
CSV_READER_TARGET = "src.utils.pd.read_csv"
XLSX_READER_TARGET = "src.utils.pd.read_excel"

EXPECTED_OPERATION = {
    "id": 650703,
    "state": "EXECUTED",
    "date": "2023-09-05T11:30:32Z",
    "amount": 16210,
    "currency_name": "Sol",
    "currency_code": "PEN",
    "from": "Счет 58803664561298323391",
    "to": "Счет 39745660563456619397",
    "description": "Перевод организации",
}


def _sample_dataframe() -> pd.DataFrame:
    """Собрать таблицу с одной операцией, как её отдаёт pandas."""
    return pd.DataFrame(
        [
            {
                "id": 650703.0,
                "state": "EXECUTED",
                "date": "2023-09-05T11:30:32Z",
                "amount": 16210.0,
                "currency_name": "Sol",
                "currency_code": "PEN",
                "from": "Счет 58803664561298323391",
                "to": "Счет 39745660563456619397",
                "description": "Перевод организации",
            }
        ]
    )


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_uses_patch(read_csv_mock: Mock) -> None:
    """CSV читается через pd.read_csv с нужным разделителем и кодировкой."""
    read_csv_mock.return_value = _sample_dataframe()

    operations = load_operations_from_csv("operations.csv")

    read_csv_mock.assert_called_once_with("operations.csv", sep=";", encoding="utf-8")
    assert operations == [EXPECTED_OPERATION]


@patch(XLSX_READER_TARGET)
def test_load_operations_from_xlsx_uses_patch(read_excel_mock: Mock) -> None:
    """XLSX читается через pd.read_excel с движком openpyxl."""
    read_excel_mock.return_value = _sample_dataframe()

    operations = load_operations_from_xlsx("operations.xlsx")

    read_excel_mock.assert_called_once_with("operations.xlsx", engine="openpyxl")
    assert operations == [EXPECTED_OPERATION]


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_normalizes_columns_and_missing_values(read_csv_mock: Mock) -> None:
    """Колонки приводятся к нижнему регистру, NaN становится None."""
    read_csv_mock.return_value = pd.DataFrame(
        [{"ID": 1.0, "State": "EXECUTED", " amount ": 500.0, "FROM": None, "description": float("nan")}]
    )

    operations = load_operations_from_csv("operations.csv")

    assert operations == [
        {"id": 1, "state": "EXECUTED", "amount": 500, "from": None, "description": None}
    ]


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_keeps_fractional_amount(read_csv_mock: Mock) -> None:
    """Дробная сумма не округляется до целого числа."""
    read_csv_mock.return_value = pd.DataFrame([{"id": 2.0, "amount": 4937.25}])

    operations = load_operations_from_csv("operations.csv")

    assert operations == [{"id": 2, "amount": 4937.25}]


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_missing_file(read_csv_mock: Mock) -> None:
    """Если файла нет, возвращается пустой список без исключения."""
    read_csv_mock.side_effect = FileNotFoundError("нет файла")

    assert load_operations_from_csv("absent.csv") == []


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_empty_file(read_csv_mock: Mock) -> None:
    """Пустой CSV даёт пустой список."""
    read_csv_mock.side_effect = pd.errors.EmptyDataError("нет колонок")

    assert load_operations_from_csv("empty.csv") == []


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_parser_error(read_csv_mock: Mock) -> None:
    """Битый CSV не приводит к исключению наружу."""
    read_csv_mock.side_effect = pd.errors.ParserError("сломанный файл")

    assert load_operations_from_csv("broken.csv") == []


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_permission_error(read_csv_mock: Mock) -> None:
    """Ошибка доступа к файлу тоже превращается в пустой список."""
    read_csv_mock.side_effect = PermissionError("нет доступа")

    assert load_operations_from_csv("locked.csv") == []


@patch(CSV_READER_TARGET)
def test_load_operations_from_csv_empty_dataframe(read_csv_mock: Mock) -> None:
    """Файл только с заголовком даёт пустой список."""
    read_csv_mock.return_value = pd.DataFrame(columns=["id", "amount"])

    assert load_operations_from_csv("only_header.csv") == []


@patch(XLSX_READER_TARGET)
def test_load_operations_from_xlsx_missing_file(read_excel_mock: Mock) -> None:
    """Если Excel-файла нет, возвращается пустой список."""
    read_excel_mock.side_effect = FileNotFoundError("нет файла")

    assert load_operations_from_xlsx("absent.xlsx") == []


@patch(XLSX_READER_TARGET)
def test_load_operations_from_xlsx_broken_file(read_excel_mock: Mock) -> None:
    """Повреждённый Excel-файл не роняет программу."""
    read_excel_mock.side_effect = ValueError("файл не является xlsx")

    assert load_operations_from_xlsx("broken.xlsx") == []


@patch(XLSX_READER_TARGET)
def test_load_operations_from_xlsx_bad_zip(read_excel_mock: Mock) -> None:
    """XLSX — это zip-архив; битый архив тоже даёт пустой список."""
    read_excel_mock.side_effect = OSError("не удалось открыть архив")

    assert load_operations_from_xlsx("archive.xlsx") == []


@patch(XLSX_READER_TARGET)
def test_load_operations_from_xlsx_empty_dataframe(read_excel_mock: Mock) -> None:
    """Пустая таблица Excel даёт пустой список."""
    read_excel_mock.return_value = pd.DataFrame()

    assert load_operations_from_xlsx("empty.xlsx") == []


def test_normalize_value_converts_whole_float_to_int() -> None:
    """Целые значения в колонках id/amount приводятся к int."""
    assert _normalize_value("amount", 500.0) == 500
    assert _normalize_value("id", 3.0) == 3


def test_normalize_value_keeps_other_types() -> None:
    """None, дробные числа и строки остаются как есть."""
    assert _normalize_value("amount", None) is None
    assert _normalize_value("amount", 4937.25) == 4937.25
    assert _normalize_value("state", "EXECUTED") == "EXECUTED"
    assert _normalize_value("from", 42) == 42


def test_readers_are_documented() -> None:
    """У публичных функций чтения есть docstring."""
    for function in (load_operations_from_csv, load_operations_from_xlsx):
        docstring = inspect.getdoc(function)
        assert docstring, f"нет docstring у {function.__name__}"
        assert ":param file_path:" in docstring
        assert ":return:" in docstring


def test_public_functions_are_pep8_named() -> None:
    """Имена публичных функций — snake_case без заглавных букв."""
    for function in (load_operations_from_csv, load_operations_from_xlsx):
        name = function.__name__
        assert name.islower(), name
        assert "__" not in name


def test_load_operations_from_csv_real_file() -> None:
    """Реальный CSV из data/ читается как список словарей с операциями."""
    operations = load_operations_from_csv(CSV_FILE)

    assert len(operations) == 1000
    assert operations[0]["id"] == 650703
    assert operations[0]["currency_code"] == "PEN"
    assert set(operations[0]) >= {"id", "state", "date", "amount", "currency_code", "description"}


@pytest.mark.filterwarnings("ignore:.*openpyxl.*")
def test_load_operations_from_xlsx_real_file() -> None:
    """Реальный XLSX из data/ читается в такую же структуру, как CSV."""
    operations = load_operations_from_xlsx(XLSX_FILE)

    assert len(operations) == 1000
    assert operations[0]["id"] == 650703
    assert operations[0]["amount"] == 16210
    assert operations[0]["description"] == "Перевод организации"
