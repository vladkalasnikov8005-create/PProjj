"""Тесты итератора товаров одной категории (дополнительное задание)."""

import pytest

from src.category import Category
from src.category_iterator import CategoryIterator
from src.product import Product


def _category() -> Category:
    """Собрать категорию с тремя товарами для тестов итератора."""
    return Category(
        "Смартфоны",
        "Мобильные телефоны",
        [
            Product("Samsung", "Флагман", 180000.0, 5),
            Product("Iphone", "Флагман", 210000.0, 8),
            Product("Xiaomi", "Средний класс", 31000.0, 14),
        ],
    )


def test_iterator_returns_products_in_insertion_order() -> None:
    """Итератор выдаёт товары в том порядке, в каком они лежат в категории."""
    category = _category()

    names = [product.name for product in CategoryIterator(category)]

    assert names == ["Samsung", "Iphone", "Xiaomi"]


def test_iterator_works_in_for_loop() -> None:
    """По итератору можно пройтись обычным циклом for."""
    collected: list[str] = []

    for product in CategoryIterator(_category()):
        collected.append(str(product))

    assert collected[0] == "Samsung, 180000.0 руб. Остаток: 5 шт."
    assert len(collected) == 3


def test_iterator_is_iterable_and_iterator_at_once() -> None:
    """Итератор возвращает себя из __iter__ и сам реализует __next__."""
    iterator = CategoryIterator(_category())

    assert iter(iterator) is iterator


def test_empty_category_iterator_stops_immediately() -> None:
    """Для пустой категории первый же шаг даёт StopIteration."""
    iterator = CategoryIterator(Category("Пустая", "Товаров нет"))

    with pytest.raises(StopIteration):
        next(iterator)


def test_iterator_stops_after_last_product() -> None:
    """После последнего товара следующий вызов даёт StopIteration."""
    iterator = CategoryIterator(_category())
    next(iterator)
    next(iterator)
    next(iterator)

    with pytest.raises(StopIteration):
        next(iterator)


def test_iterator_sees_snapshot_of_products() -> None:
    """Итератор фиксирует список на момент создания и не ломается от add_product."""
    category = _category()
    iterator = CategoryIterator(category)

    category.add_product(Product("Новый", "Добавлен позже", 1000.0, 1))

    assert len(list(iterator)) == 3


def test_items_property_returns_copy_of_private_list() -> None:
    """Свойство items отдаёт копию: изменение копии не трогает категорию."""
    category = _category()

    items = category.items
    items.clear()

    assert len(category.items) == 3
    assert str(category) == "Смартфоны, количество продуктов: 27 шт."
