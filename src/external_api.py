import logging
import os
from typing import Any

import requests

from src.utils import load_dotenv

logger = logging.getLogger(__name__)

Operation = dict[str, Any]

API_KEY_ENV = "EXCHANGE_RATES_API_KEY"
API_BASE_URL_ENV = "EXCHANGE_RATES_BASE_URL"
DEFAULT_API_BASE_URL = "https://api.apilayer.com/exchangerates_data"
TARGET_CURRENCY = "RUB"
CONVERSION_TIMEOUT = 10


def _get_api_key() -> str:
    """Вернуть токен Exchange Rates Data API из переменных окружения.

    :return: токен доступа к API.
    :raises RuntimeError: если токен не передан в окружении.
    """
    load_dotenv()
    api_key = os.getenv(API_KEY_ENV, "").strip()
    if not api_key:
        logger.error("Не задана переменная окружения %s", API_KEY_ENV)
        raise RuntimeError(f"Не задан {API_KEY_ENV}. Скопируйте .env.example в .env и заполните его.")
    return api_key


def _get_conversion_rate(from_currency: str, to_currency: str = TARGET_CURRENCY) -> float:
    """Запросить текущий курс валюты у внешнего сервиса.

    :param from_currency: код исходной валюты, например ``USD``.
    :param to_currency: код целевой валюты, по умолчанию ``RUB``.
    :return: курс конвертации из ``from_currency`` в ``to_currency``.
    :raises RuntimeError: если API вернул ошибку или некорректный ответ.
    """
    api_key = _get_api_key()
    base_url = os.getenv(API_BASE_URL_ENV, DEFAULT_API_BASE_URL).rstrip("/")
    url = f"{base_url}/convert"
    params: dict[str, Any] = {"from": from_currency, "to": to_currency, "amount": 1}
    headers: dict[str, str] = {"apikey": api_key}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=CONVERSION_TIMEOUT)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
    except requests.RequestException as error:
        logger.error("Ошибка запроса курса валют: %s", error)
        raise RuntimeError("Не удалось получить курс валют") from error
    except ValueError as error:
        logger.error("API вернул не JSON: %s", error)
        raise RuntimeError("Некорректный ответ сервиса курсов валют") from error

    try:
        rate = float(payload["result"])
    except (KeyError, TypeError, ValueError) as error:
        logger.error("В ответе API нет поля result: %s", payload)
        raise RuntimeError("Сервис курсов валют не вернул результат") from error

    return rate


def _extract_amount(transaction: Operation) -> float:
    """Достать сумму операции из словаря транзакции.

    :param transaction: словарь с данными о транзакции.
    :return: сумма операции в исходной валюте.
    :raises RuntimeError: если структура транзакции не содержит суммы.
    """
    try:
        return float(transaction["operationAmount"]["amount"])
    except (KeyError, TypeError, ValueError) as error:
        logger.error("Некорректная структура транзакции: %s", transaction)
        raise RuntimeError("В транзакции отсутствует сумма операции") from error


def _extract_currency(transaction: Operation) -> str:
    """Достать код валюты транзакции по стандарту ISO 4217.

    :param transaction: словарь с данными о транзакции.
    :return: код валюты в верхнем регистре, например ``RUB``.
    :raises RuntimeError: если структура транзакции не содержит валюты.
    """
    try:
        code = transaction["operationAmount"]["currency"]["code"]
    except (KeyError, TypeError) as error:
        logger.error("Некорректная структура транзакции: %s", transaction)
        raise RuntimeError("В транзакции отсутствует валюта операции") from error

    if not isinstance(code, str) or not code.strip():
        raise RuntimeError("В транзакции указан некорректный код валюты")
    return code.strip().upper()


def transaction_amount_to_rub(transaction: Operation) -> float:
    """Вернуть сумму транзакции в рублях.

    Сумма в RUB возвращается как есть. Для USD и EUR текущий курс запрашивается
    у Exchange Rates Data API и сумма пересчитывается в рубли.

    :param transaction: словарь с данными о транзакции.
    :return: сумма транзакции в рублях, тип ``float``.
    :raises RuntimeError: если сумму или валюту не удалось определить, а также
        если курс валют получить не удалось.
    """
    amount = _extract_amount(transaction)
    currency = _extract_currency(transaction)

    if currency == TARGET_CURRENCY:
        return float(amount)

    rate = _get_conversion_rate(currency)
    return float(amount * rate)
