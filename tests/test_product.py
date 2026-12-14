"""Тесты модели товара, цены и фабричного метода."""

import pytest

from src.product import Product


def test_product_saves_constructor_arguments() -> None:
    """Поля товара совпадают со значениями, переданными конструктору."""
    product = Product("Чай", "Листовой чёрный чай", 450.5, 12)

    assert product.name == "Чай"
    assert product.description == "Листовой чёрный чай"
    assert product.price == 450.5
    assert product.quantity == 12


def test_new_product_creates_product_from_dictionary() -> None:
    """Класс-метод создаёт товар на основе словаря."""
    product = Product.new_product(
        {
            "name": "Кофе",
            "description": "Зёрна арабики",
            "price": 790.0,
            "quantity": 8,
        }
    )

    assert isinstance(product, Product)
    assert product.name == "Кофе"
    assert product.description == "Зёрна арабики"
    assert product.price == 790.0
    assert product.quantity == 8


def test_new_product_merges_duplicate_and_keeps_higher_price() -> None:
    """Дубликат по имени увеличивает количество и обновляет цену вверх."""
    existing_product = Product("Кофе", "Арабика", 700.0, 5)
    products = [existing_product]

    result = Product.new_product(
        {
            "name": " кофе ",
            "description": "Новая поставка",
            "price": 850.0,
            "quantity": 3,
        },
        products,
    )

    assert result is existing_product
    assert existing_product.quantity == 8
    assert existing_product.price == 850.0
    assert len(products) == 1


def test_new_product_merges_duplicate_without_lowering_price() -> None:
    """При дубликате с меньшей ценой остаётся прежняя цена."""
    existing_product = Product("Кофе", "Арабика", 700.0, 5)

    result = Product.new_product(
        {
            "name": "Кофе",
            "description": "Новая поставка",
            "price": 650.0,
            "quantity": 2,
        },
        [existing_product],
    )

    assert result is existing_product
    assert existing_product.quantity == 7
    assert existing_product.price == 700.0


def test_positive_price_can_be_set() -> None:
    """Положительное значение цены сохраняется."""
    product = Product("Чай", "Чёрный", 450.0, 12)

    product.price = 500.0

    assert product.price == 500.0


@pytest.mark.parametrize("invalid_price", [0, -10.0])
def test_nonpositive_price_is_rejected(invalid_price: float, capsys: pytest.CaptureFixture[str]) -> None:
    """Нулевую и отрицательную цену нельзя сохранить."""
    product = Product("Чай", "Чёрный", 450.0, 12)
    capsys.readouterr()  # отбрасываем строку миксина о создании объекта

    product.price = invalid_price

    assert product.price == 450.0
    assert capsys.readouterr().out == "Цена не должна быть нулевая или отрицательная\n"


def test_price_reduction_can_be_declined(monkeypatch: pytest.MonkeyPatch) -> None:
    """Любой ответ, кроме y, отменяет снижение цены."""
    product = Product("Чай", "Чёрный", 450.0, 12)
    monkeypatch.setattr("builtins.input", lambda _prompt: "n")

    product.price = 400.0

    assert product.price == 450.0


def test_price_reduction_is_applied_after_confirmation(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ответ y подтверждает снижение цены."""
    product = Product("Чай", "Чёрный", 450.0, 12)
    monkeypatch.setattr("builtins.input", lambda _prompt: " Y ")

    product.price = 400.0

    assert product.price == 400.0


def test_product_str_matches_required_format() -> None:
    """Строковое представление товара совпадает с форматом из задания."""
    product = Product("Samsung Galaxy S23 Ultra", "256GB, Серый цвет", 180000.0, 5)

    assert str(product) == "Samsung Galaxy S23 Ultra, 180000.0 руб. Остаток: 5 шт."


def test_product_str_uses_current_price_and_quantity() -> None:
    """Строка отражает актуальные цену и остаток, а не исходные значения."""
    product = Product("Чай", "Чёрный", 450.0, 12)
    product.price = 500.0
    product.quantity = 3

    assert str(product) == "Чай, 500.0 руб. Остаток: 3 шт."


def test_product_addition_returns_total_stock_value() -> None:
    """Сложение двух товаров даёт сумму произведений цены на количество."""
    first = Product("Товар A", "Описание", 100.0, 10)
    second = Product("Товар B", "Описание", 200.0, 2)

    assert first + second == 1400.0


def test_product_addition_is_symmetric() -> None:
    """Порядок слагаемых не влияет на результат."""
    first = Product("Товар A", "Описание", 100.0, 10)
    second = Product("Товар B", "Описание", 200.0, 2)

    assert first + second == second + first


def test_product_addition_with_zero_quantity() -> None:
    """Товар с нулевым остатком не может участвовать в сложении.

    Начиная с 17.1 товар с нулевым количеством вообще не создаётся, поэтому
    прежний сценарий «сложить с нулевым остатком» превратился в проверку,
    что такой товар не создастся.
    """
    in_stock = Product("Товар A", "Описание", 100.0, 10)

    with pytest.raises(ValueError):
        Product("Товар B", "Описание", 200.0, 0)

    assert in_stock + Product("Товар B", "Описание", 200.0, 1) == 1200.0


def test_product_addition_result_is_float() -> None:
    """Результат сложения — число с плавающей точкой."""
    first = Product("Товар A", "Описание", 99.5, 3)
    second = Product("Товар B", "Описание", 10.0, 1)

    assert isinstance(first + second, float)
    assert first + second == 308.5
