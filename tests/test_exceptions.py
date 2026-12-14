"""Тесты домашней работы 17.1: исключения и средняя цена категории."""

import pytest

from src.category import Category
from src.exceptions import ZeroQuantityError
from src.order import Order
from src.product import Product


def test_zero_quantity_raises_value_error() -> None:
    """Товар с нулевым количеством не создаётся: поднимается ValueError."""
    with pytest.raises(ValueError):
        Product("Бракованный товар", "Неверное количество", 1000.0, 0)


def test_zero_quantity_error_message() -> None:
    """Сообщение об ошибке совпадает с текстом из задания."""
    with pytest.raises(ValueError) as error_info:
        Product("Бракованный товар", "Неверное количество", 1000.0, 0)

    assert str(error_info.value) == "Товар с нулевым количеством не может быть добавлен"


def test_negative_quantity_raises_value_error() -> None:
    """Отрицательное количество тоже запрещено."""
    with pytest.raises(ValueError):
        Product("Бракованный товар", "Неверное количество", 1000.0, -3)


def test_zero_quantity_raises_custom_exception() -> None:
    """Поднимается именно пользовательский ZeroQuantityError, а не голый ValueError."""
    with pytest.raises(ZeroQuantityError):
        Product("Бракованный товар", "Неверное количество", 1000.0, 0)


def test_zero_quantity_error_is_value_error_subclass() -> None:
    """Пользовательское исключение наследуется от ValueError — старый код не ломается."""
    assert issubclass(ZeroQuantityError, ValueError)


def test_positive_quantity_creates_product() -> None:
    """С положительным количеством товар создаётся как обычно."""
    product = Product("Товар", "Описание", 100.0, 1)

    assert product.quantity == 1
    assert product.name == "Товар"


def test_object_is_not_created_when_quantity_is_zero() -> None:
    """Исключение прерывает создание: счётчики категории не меняются."""
    category = Category("Смартфоны", "Категория смартфонов")

    with pytest.raises(ValueError):
        category.add_product(Product("Бракованный товар", "Неверное количество", 1000.0, 0))

    assert Category.product_count == 0
    assert category.items == []


def test_middle_price_of_category() -> None:
    """Средняя цена — сумма цен, делённая на количество товаров."""
    products = [
        Product("Товар A", "Описание", 100.0, 10),
        Product("Товар B", "Описание", 200.0, 5),
        Product("Товар C", "Описание", 600.0, 1),
    ]
    category = Category("Смартфоны", "Категория смартфонов", products)

    assert category.middle_price() == 300.0


def test_middle_price_ignores_quantity() -> None:
    """Количество товара на складе не влияет на среднюю цену."""
    with_many = Category("Первая", "Описание", [Product("Товар", "Описание", 100.0, 1000)])
    with_one = Category("Вторая", "Описание", [Product("Товар", "Описание", 100.0, 1)])

    assert with_many.middle_price() == with_one.middle_price() == 100.0


def test_middle_price_of_empty_category_is_zero() -> None:
    """Для пустой категории деление на ноль перехватывается и возвращается ноль."""
    category = Category("Пустая категория", "Категория без продуктов", [])

    assert category.middle_price() == 0


def test_middle_price_of_category_without_products_argument() -> None:
    """Категория без переданного списка тоже даёт ноль, а не падает."""
    assert Category("Пустая категория", "Категория без продуктов").middle_price() == 0


def test_middle_price_returns_int_zero_type() -> None:
    """В пустой категории возвращается целый ноль, как в задании."""
    category = Category("Пустая категория", "Категория без продуктов", [])

    assert category.middle_price() == 0
    assert isinstance(category.middle_price(), int)


def test_middle_price_works_with_product_subclasses() -> None:
    """Наследники Product тоже участвуют в расчёте средней цены."""
    from src.products import LawnGrass, Smartphone

    category = Category(
        "Смартфоны",
        "Категория смартфонов",
        [
            Smartphone("Iphone 15", "512GB", 200000.0, 8, 98.2, "15", 512, "Gray space"),
            LawnGrass("Газонная трава", "Элитная", 100000.0, 20, "Россия", "7 дней", "Зеленый"),
        ],
    )

    assert category.middle_price() == 150000.0


def test_add_product_prints_success_message(capsys: pytest.CaptureFixture[str]) -> None:
    """При успешном добавлении печатается сообщение о добавлении и итог обработки."""
    category = Category("Смартфоны", "Категория смартфонов")
    capsys.readouterr()  # отбрасываем строку миксина о создании категории, если она есть

    category.add_product(Product("Iphone 15", "512GB", 210000.0, 8))

    captured = capsys.readouterr().out
    assert "Товар Iphone 15 добавлен в категорию Смартфоны" in captured
    assert captured.rstrip().endswith("Обработка добавления товара завершена")


def test_add_product_prints_error_for_zero_quantity(capsys: pytest.CaptureFixture[str]) -> None:
    """Товар с нулевым количеством не добавляется, но обработка завершается корректно."""
    category = Category("Смартфоны", "Категория смартфонов")
    product = Product("Iphone 15", "512GB", 210000.0, 8)
    product.quantity = 0
    capsys.readouterr()

    category.add_product(product)

    captured = capsys.readouterr().out
    assert "Товар с нулевым количеством не может быть добавлен" in captured
    assert "Обработка добавления товара завершена" in captured
    assert "добавлен в категорию" not in captured
    assert category.items == []


def test_add_product_finally_printed_in_both_cases(capsys: pytest.CaptureFixture[str]) -> None:
    """Блок finally печатает итог и при успехе, и при ошибке."""
    category = Category("Смартфоны", "Категория смартфонов")
    zero_product = Product("Iphone 15", "512GB", 210000.0, 8)
    zero_product.quantity = 0
    capsys.readouterr()

    category.add_product(Product("Iphone 15", "512GB", 210000.0, 8))
    success_output = capsys.readouterr().out
    category.add_product(zero_product)
    error_output = capsys.readouterr().out

    assert success_output.count("Обработка добавления товара завершена") == 1
    assert error_output.count("Обработка добавления товара завершена") == 1


def test_add_product_still_rejects_non_product() -> None:
    """Проверка типа осталась прежней: TypeError до проверки количества."""
    category = Category("Смартфоны", "Категория смартфонов")

    with pytest.raises(TypeError):
        category.add_product("Not a product")  # type: ignore[arg-type]


def test_order_keeps_own_quantity_check() -> None:
    """Заказ по-прежнему не принимает нулевое количество."""
    product = Product("Товар", "Описание", 100.0, 5)

    with pytest.raises(ValueError):
        Order(product, 0)


def test_order_creation_is_not_affected_by_zero_quantity_rule() -> None:
    """Обычный заказ создаётся и считает стоимость."""
    order = Order(Product("Товар", "Описание", 100.0, 5), 3)

    assert order.total_cost == 300.0
    assert order.total_quantity() == 3
