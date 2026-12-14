"""Тесты модели категории, приватного списка и счётчиков."""

import pytest

from src.category import Category
from src.product import Product


def test_category_saves_constructor_arguments_and_formats_products() -> None:
    """Категория хранит данные и возвращает товары в строковом формате."""
    products = [
        Product("Кружка", "Керамическая", 350.0, 4),
        Product("Тарелка", "Белая", 180, 6),
    ]

    category = Category("Посуда", "Для кухни", products)

    assert category.name == "Посуда"
    assert category.description == "Для кухни"
    assert category.products == (
        "Кружка, 350.0 руб. Остаток: 4 шт.\n"
        "Тарелка, 180 руб. Остаток: 6 шт.\n"
    )
    assert not hasattr(category, "__products")
    assert Category.category_count == 1
    assert Category.product_count == 2


def test_add_product_returns_none_and_updates_private_list_and_counter() -> None:
    """Метод добавляет продукт, ничего не возвращает и увеличивает счётчик."""
    category = Category("Посуда", "Для кухни")
    product = Product("Кружка", "Керамическая", 350.0, 4)

    category.add_product(product)

    assert category.products == "Кружка, 350.0 руб. Остаток: 4 шт.\n"
    assert Category.product_count == 1


def test_empty_category_has_empty_products_string() -> None:
    """У пустой категории геттер возвращает пустую строку."""
    category = Category("Пустая", "Товаров пока нет")

    assert category.products == ""
    assert Category.category_count == 1
    assert Category.product_count == 0


def test_category_counters_accumulate_across_categories_and_additions() -> None:
    """Счётчики учитывают начальные товары и товары, добавленные позже."""
    first_product = Product("Книга", "Роман", 650.0, 3)
    second_product = Product("Лампа", "Настольная", 1200.0, 2)
    first_category = Category("Книги", "Литература", [first_product])
    second_category = Category("Дом", "Товары для дома", [second_product])

    second_category.add_product(Product("Свеча", "Ароматическая", 300.0, 6))

    assert Category.category_count == 2
    assert Category.product_count == 3
    assert first_category.products == "Книга, 650.0 руб. Остаток: 3 шт.\n"
    assert second_category.products == (
        "Лампа, 1200.0 руб. Остаток: 2 шт.\n"
        "Свеча, 300.0 руб. Остаток: 6 шт.\n"
    )


def test_category_str_shows_total_quantity_of_all_products() -> None:
    """Строка категории содержит суммарный остаток всех товаров."""
    products = [
        Product("Смартфон", "Флагман", 180000.0, 5),
        Product("Смартфон", "Средний класс", 31000.0, 14),
    ]

    category = Category("Смартфоны", "Мобильные телефоны", products)

    assert str(category) == "Смартфоны, количество продуктов: 19 шт."


def test_empty_category_str_shows_zero_quantity() -> None:
    """У пустой категории в строке нулевое количество."""
    category = Category("Пустая", "Товаров нет")

    assert str(category) == "Пустая, количество продуктов: 0 шт."


def test_category_str_updates_after_adding_product() -> None:
    """После add_product строка категории пересчитывается."""
    category = Category("Посуда", "Для кухни", [Product("Кружка", "Керамическая", 350.0, 4)])

    category.add_product(Product("Тарелка", "Белая", 180.0, 6))

    assert str(category) == "Посуда, количество продуктов: 10 шт."


def test_category_products_uses_product_str() -> None:
    """Геттер products собирает строки товаров через их __str__."""
    category = Category("Посуда", "Для кухни", [Product("Кружка", "Керамическая", 350.0, 4)])

    assert category.products == f"{category.items[0]}\n"


def test_category_accepts_product_subclasses() -> None:
    """В категорию можно добавлять наследников Product: смартфон и траву."""
    from src.products import LawnGrass, Smartphone

    category = Category("Смартфоны", "Высокотехнологичные смартфоны")

    category.add_product(Smartphone("Iphone 15", "512GB", 210000.0, 8, 98.2, "15", 512, "Gray space"))
    category.add_product(LawnGrass("Газонная трава", "Элитная", 500.0, 20, "Россия", "7 дней", "Зеленый"))

    assert Category.product_count == 2
    assert len(category.items) == 2
    assert str(category) == "Смартфоны, количество продуктов: 28 шт."


def test_add_product_rejects_non_product_object() -> None:
    """Строку вместо товара добавить нельзя: поднимается TypeError."""
    category = Category("Смартфоны", "Высокотехнологичные смартфоны")

    with pytest.raises(TypeError):
        category.add_product("Not a product")  # type: ignore[arg-type]

    assert Category.product_count == 0
    assert category.items == []


def test_add_product_rejects_number_and_none() -> None:
    """Число и None тоже не являются продуктами и отвергаются."""
    category = Category("Смартфоны", "Высокотехнологичные смартфоны")

    for invalid_value in (42, None, ["Iphone"]):
        with pytest.raises(TypeError):
            category.add_product(invalid_value)  # type: ignore[arg-type]

    assert Category.product_count == 0


def test_category_constructor_rejects_non_product_items() -> None:
    """Если в начальном списке есть не продукт, конструктор поднимает TypeError."""
    with pytest.raises(TypeError):
        Category("Смартфоны", "Высокотехнологичные смартфоны", ["Not a product"])  # type: ignore[list-item]
