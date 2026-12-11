import json
import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

Operation = dict[str, Any]

DEFAULT_ENV_PATH = ".env"


def load_operations(file_path: str) -> list[Operation]:
    """Прочитать JSON-файл с транзакциями и вернуть список словарей.

    Исключения наружу не выбрасываются: если файла нет, он пустой, содержит
    битый JSON или в нём лежит не список, возвращается пустой список, чтобы
    вызывающий код работал с данными единообразно.

    :param file_path: путь к JSON-файлу с данными о финансовых транзакциях.
    :return: список словарей с транзакциями либо пустой список.
    """
    try:
        with open(file_path, encoding="utf-8") as json_file:
            data = json.load(json_file)
    except FileNotFoundError:
        logger.warning("Файл с операциями не найден: %s", file_path)
        return []
    except (json.JSONDecodeError, UnicodeDecodeError):
        logger.warning("Файл не содержит корректный JSON: %s", file_path)
        return []
    except OSError:
        logger.warning("Не удалось прочитать файл с операциями: %s", file_path)
        return []

    if not isinstance(data, list):
        logger.warning("В файле ожидался список транзакций: %s", file_path)
        return []

    return [item for item in data if isinstance(item, dict)]


def load_dotenv(env_path: str = DEFAULT_ENV_PATH) -> None:
    """Загрузить переменные окружения из файла ``.env``.

    Уже заданные переменные не перезаписываются, чтобы реальный токен из
    окружения не подменялся значением из шаблона. Сторонняя библиотека не
    нужна — хватает стандартного модуля ``os``.

    :param env_path: путь к файлу с переменными окружения.
    """
    if not os.path.exists(env_path):
        return

    with open(env_path, encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
