from typing import Any
from unittest.mock import Mock, patch

import pytest
import requests

from src import external_api
from src.external_api import transaction_amount_to_rub

Operation = dict[str, Any]


def make_transaction(amount: str, code: str) -> Operation:
    """Собрать тестовую транзакцию с нужной суммой и валютой."""
    return {
        "id": 1,
        "state": "EXECUTED",
        "operationAmount": {"amount": amount, "currency": {"name": code, "code": code}},
        "description": "Перевод организации",
    }


def make_response(payload: Operation) -> Mock:
    """Создать мок ответа сервиса курсов валют."""
    response = Mock()
    response.status_code = 200
    response.json.return_value = payload
    response.raise_for_status.return_value = None
    return response


def test_rub_amount_returned_without_api_call(monkeypatch: pytest.MonkeyPatch) -> None:
    """Для RUB внешний API не вызывается, сумма возвращается как есть."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")

    with patch.object(external_api.requests, "get") as mocked_get:
        result = transaction_amount_to_rub(make_transaction("31957.58", "RUB"))

    assert result == 31957.58
    assert isinstance(result, float)
    mocked_get.assert_not_called()


@patch("src.external_api.requests.get")
def test_usd_amount_converted_with_api(mocked_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Сумма в USD пересчитывается по курсу, полученному из API."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_get.return_value = make_response({"result": 75.0})

    result = transaction_amount_to_rub(make_transaction("100.0", "USD"))

    assert result == pytest.approx(7500.0)
    mocked_get.assert_called_once()
    _, kwargs = mocked_get.call_args
    assert kwargs["params"] == {"from": "USD", "to": "RUB", "amount": 1}
    assert kwargs["headers"] == {"apikey": "test-token"}


@patch("src.external_api.requests.get")
def test_eur_amount_converted_with_api(mocked_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Сумма в EUR пересчитывается по курсу, полученному из API."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_get.return_value = make_response({"result": 90.5})

    assert transaction_amount_to_rub(make_transaction("10.0", "EUR")) == pytest.approx(905.0)


@patch("src.external_api._get_conversion_rate")
def test_conversion_uses_returned_rate(mocked_rate: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Расчёт использует полученный курс и не делает запросов сам."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_rate.return_value = 2.0

    assert transaction_amount_to_rub(make_transaction("21.5", "USD")) == pytest.approx(43.0)
    mocked_rate.assert_called_once_with("USD")


def test_missing_api_key_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """Без токена конвертация невозможна — поднимается понятная ошибка."""
    monkeypatch.delenv(external_api.API_KEY_ENV, raising=False)
    monkeypatch.setattr(external_api, "load_dotenv", lambda *args, **kwargs: None)

    with pytest.raises(RuntimeError, match="EXCHANGE_RATES_API_KEY"):
        transaction_amount_to_rub(make_transaction("100.0", "USD"))


@patch("src.external_api.requests.get")
def test_api_error_raises_runtime_error(mocked_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """При сетевой ошибке поднимается RuntimeError, а не исключение requests."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_get.side_effect = requests.RequestException("boom")

    with pytest.raises(RuntimeError, match="курс валют"):
        transaction_amount_to_rub(make_transaction("100.0", "USD"))


@patch("src.external_api.requests.get")
def test_api_response_without_result_raises(mocked_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ответ API без поля result не превращается в мусорное число."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_get.return_value = make_response({"success": False})

    with pytest.raises(RuntimeError, match="не вернул результат"):
        transaction_amount_to_rub(make_transaction("100.0", "USD"))


@patch("src.external_api.requests.get")
def test_api_returns_non_numeric_rate(mocked_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Если курс в ответе не число, поднимается RuntimeError."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_get.return_value = make_response({"result": "не число"})

    with pytest.raises(RuntimeError, match="не вернул результат"):
        transaction_amount_to_rub(make_transaction("100.0", "USD"))


@patch("src.external_api.requests.get")
def test_api_returns_invalid_json(mocked_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Невалидный JSON в ответе обрабатывается как ошибка сервиса."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_get.return_value = Mock(**{"raise_for_status.return_value": None})
    mocked_get.return_value.json.side_effect = ValueError("no json")

    with pytest.raises(RuntimeError, match="Некорректный ответ"):
        transaction_amount_to_rub(make_transaction("100.0", "USD"))


def test_transaction_without_amount_raises() -> None:
    """Транзакция без суммы не даёт результата."""
    broken: Operation = {"operationAmount": {"currency": {"code": "RUB"}}}

    with pytest.raises(RuntimeError, match="сумма операции"):
        transaction_amount_to_rub(broken)


def test_transaction_without_currency_raises() -> None:
    """Транзакция без кода валюты не даёт результата."""
    broken: Operation = {"operationAmount": {"amount": "100.0", "currency": {}}}

    with pytest.raises(RuntimeError, match="валюта операции"):
        transaction_amount_to_rub(broken)


def test_transaction_with_blank_currency_code_raises() -> None:
    """Пустой код валюты считается некорректным."""
    broken: Operation = {"operationAmount": {"amount": "100.0", "currency": {"code": "  "}}}

    with pytest.raises(RuntimeError, match="некорректный код валюты"):
        transaction_amount_to_rub(broken)


@patch("src.external_api.requests.get")
def test_lowercase_currency_code_is_normalized(mocked_get: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Код валюты в нижнем регистре приводится к верхнему."""
    monkeypatch.setenv(external_api.API_KEY_ENV, "test-token")
    mocked_get.return_value = make_response({"result": 2.0})

    assert transaction_amount_to_rub(make_transaction("5.0", "usd")) == pytest.approx(10.0)
