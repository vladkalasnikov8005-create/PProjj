import json
import os
from pathlib import Path

import pytest

from src.utils import load_dotenv, load_operations

DATA_FILE = str(Path(__file__).parent.parent / "data" / "operations.json")


def test_load_operations_returns_list_of_dicts() -> None:
    """Реальный файл из data/ читается как список словарей."""
    operations = load_operations(DATA_FILE)

    assert isinstance(operations, list)
    assert operations, "ожидался непустой список операций"
    assert all(isinstance(item, dict) for item in operations)


def test_load_operations_missing_file(tmp_path: Path) -> None:
    """Для отсутствующего файла возвращается пустой список."""
    assert load_operations(str(tmp_path / "no_such_file.json")) == []


def test_load_operations_empty_file(tmp_path: Path) -> None:
    """Пустой файл не является корректным JSON, поэтому возвращается список."""
    empty_file = tmp_path / "empty.json"
    empty_file.write_text("", encoding="utf-8")

    assert load_operations(str(empty_file)) == []


def test_load_operations_empty_list(tmp_path: Path) -> None:
    """Пустой JSON-массив даёт пустой список транзакций."""
    empty_list = tmp_path / "empty_list.json"
    empty_list.write_text("[]", encoding="utf-8")

    assert load_operations(str(empty_list)) == []


def test_load_operations_not_a_list(tmp_path: Path) -> None:
    """Если в JSON лежит словарь, а не список, возвращается пустой список."""
    not_a_list = tmp_path / "dict.json"
    not_a_list.write_text(json.dumps({"id": 1}), encoding="utf-8")

    assert load_operations(str(not_a_list)) == []


def test_load_operations_invalid_json(tmp_path: Path) -> None:
    """Битый JSON не приводит к исключению."""
    broken = tmp_path / "broken.json"
    broken.write_text("{не json", encoding="utf-8")

    assert load_operations(str(broken)) == []


def test_load_operations_filters_non_dict_items(tmp_path: Path) -> None:
    """Элементы-не-словари отбрасываются, словари остаются."""
    mixed: list[object] = [{"id": 1}, "строка", 42]
    path = tmp_path / "mixed.json"
    path.write_text(json.dumps(mixed), encoding="utf-8")

    assert load_operations(str(path)) == [{"id": 1}]


def test_load_operations_directory_is_empty(tmp_path: Path) -> None:
    """Каталог вместо файла тоже даёт пустой список, без исключения."""
    directory = tmp_path / "data_dir"
    directory.mkdir()

    assert load_operations(str(directory)) == []


def test_load_dotenv_sets_variable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Переменные из .env попадают в окружение, комментарии игнорируются."""
    monkeypatch.delenv("EXCHANGE_RATES_API_KEY", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("# комментарий\nEXCHANGE_RATES_API_KEY=test-token\n", encoding="utf-8")

    load_dotenv(str(env_file))

    assert os.environ["EXCHANGE_RATES_API_KEY"] == "test-token"


def test_load_dotenv_missing_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Отсутствие .env не приводит к ошибке."""
    monkeypatch.delenv("EXCHANGE_RATES_API_KEY", raising=False)

    load_dotenv(str(tmp_path / "absent.env"))

    assert "EXCHANGE_RATES_API_KEY" not in os.environ


def test_load_dotenv_keeps_existing_value(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Уже выставленная переменная окружения не перезаписывается из .env."""
    monkeypatch.setenv("EXCHANGE_RATES_API_KEY", "real-token")
    env_file = tmp_path / ".env"
    env_file.write_text("EXCHANGE_RATES_API_KEY=template\n", encoding="utf-8")

    load_dotenv(str(env_file))

    assert os.environ["EXCHANGE_RATES_API_KEY"] == "real-token"
