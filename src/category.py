"""Класс категории товаров с приватным списком продуктов."""

from typing import ClassVar

from src.base_storage import BaseStorage
from src.product import Product


class Category(BaseStorage):
    """Категория с названием, описанием и приватным списком товаров.

    Наследуется от :class:`BaseStorage` — общего контракта с классом заказа.
    """

    category_count: ClassVar[int] = 0
    product_count: ClassVar[int] = 0

    def __init__(self, name: str, description: str, products: list[Product] | None = None) -> None:
        """Создать категорию и добавить начальный список товаров."""
        self.name = name
        self.description = description
        self.__products: list[Product] = []

        Category.category_count += 1
        if products is not None:
            for product in products:
                self.add_product(product)

    def add_product(self, product: Product) -> None:
        """Добавить товар в приватный список и увеличить общий счётчик.

        Принимаются только объекты класса :class:`Product` и его наследники
        (например, ``Smartphone`` или ``LawnGrass``).

        :param product: товар, который добавляется в категорию.
        :raises TypeError: если передан объект, не являющийся продуктом.
        """
        if not isinstance(product, Product):
            raise TypeError("В категорию можно добавлять только объекты класса Product и его наследников")

        self.__products.append(product)
        Category.product_count += 1

    @property
    def products(self) -> str:
        """Вернуть список товаров строкой: каждый товар — через его __str__."""
        return "".join(f"{product}\n" for product in self.__products)

    def __str__(self) -> str:
        """Вернуть название категории и общий остаток товаров на складе."""
        total_quantity = sum(product.quantity for product in self.__products)
        return f"{self.name}, количество продуктов: {total_quantity} шт."

    @property
    def items(self) -> list[Product]:
        """Вернуть копию списка товаров для перебора и итератора (доп. задание)."""
        return list(self.__products)

    def total_quantity(self) -> int:
        """Вернуть суммарное количество единиц всех товаров категории."""
        return sum(product.quantity for product in self.__products)

    def total_price(self) -> float:
        """Вернуть суммарную стоимость всех товаров категории."""
        return sum(product.price * product.quantity for product in self.__products)
