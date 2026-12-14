"""Класс для перебора товаров одной категории: цикл for по объекту категории."""

from collections.abc import Iterator

from src.category import Category
from src.product import Product


class CategoryIterator(Iterator[Product]):
    """Итератор, который по очереди возвращает товары из категории.

    Получает объект категории и на каждом шаге итерации отдаёт очередной товар
    из её приватного списка. В памяти хранится только индекс текущего товара,
    копия списка товаров не создаётся.

    >>> for product in CategoryIterator(category):
    ...     print(product)
    """

    def __init__(self, category: Category) -> None:
        """Запомнить категорию и настроить индекс на первый товар.

        :param category: категория, товары которой нужно перебрать.
        """
        self._products: list[Product] = list(category.items)
        self._index = 0

    def __iter__(self) -> "CategoryIterator":
        """Вернуть сам итератор: он же является iterable для цикла for."""
        return self

    def __next__(self) -> Product:
        """Вернуть очередной товар категории.

        :return: следующий товар категории.
        :raises StopIteration: когда товары закончились.
        """
        if self._index >= len(self._products):
            raise StopIteration

        product = self._products[self._index]
        self._index += 1
        return product
