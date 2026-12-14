"""Класс товара с защищённой ценой, проверкой количества и фабричным методом."""

from __future__ import annotations

from typing import Any

from src.base_product import BaseProduct
from src.exceptions import ZeroQuantityError
from src.repr_mixin import ReprMixin


class Product(ReprMixin, BaseProduct):
    """Товар с названием, описанием, ценой и количеством на складе.

    Наследуется от :class:`BaseProduct` (общий контракт товара) и от
    :class:`ReprMixin` (печать параметров создания). Миксин стоит первым,
    чтобы его ``__init__`` и ``__repr__`` перекрывали базовые.
    """

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        """Создать товар, инициализируя цену через публичный сеттер.

        Цепочка вызовов: ``ReprMixin.__init__`` (печатает параметры) →
        ``BaseProduct.__init__`` (общие поля) → этот конструктор.

        :param name: название товара.
        :param description: описание товара.
        :param price: цена в рублях.
        :param quantity: количество на складе.
        :raises ZeroQuantityError: если количество равно нулю или меньше.
        """
        if quantity <= 0:
            raise ZeroQuantityError("Товар с нулевым количеством не может быть добавлен")

        self.__price = 0.0
        super().__init__(name, description, price, quantity)

    @property
    def price(self) -> float:
        """Вернуть цену товара."""
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        """Установить положительную цену, запросив подтверждение при её снижении."""
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return

        if new_price < self.__price:
            confirmation = input("Цена снижается. Подтвердите изменение (y/n): ").strip().lower()
            if confirmation != "y":
                return

        self.__price = new_price

    @classmethod
    def new_product(
        cls: type[Product],
        product_data: dict[str, Any],
        products: list[Product] | None = None,
    ) -> Product:
        """Создать товар из словаря, при необходимости объединяя дубликат по имени.

        При совпадении имени количество добавляется к существующему товару,
        а его цена остаётся максимальной из старой и новой.
        """
        name = str(product_data["name"])
        description = str(product_data["description"])
        price = product_data["price"]
        quantity = product_data["quantity"]

        if products is not None:
            normalized_name = name.strip().casefold()
            for existing_product in products:
                if existing_product.name.strip().casefold() == normalized_name:
                    existing_product.quantity += quantity
                    if price > existing_product.price:
                        existing_product.price = price
                    return existing_product

        return cls(name, description, price, quantity)

    def __str__(self) -> str:
        """Вернуть строковое представление товара для вывода в каталоге."""
        return f"{self.name}, {self.price} руб. Остаток: {self.quantity} шт."

    def __add__(self, other: BaseProduct) -> float:
        """Сложить два товара одного и того же класса.

        Складывать можно только товары одинакового класса: смартфон со смартфоном
        или траву газонную с травой газонной. Для разных классов поднимается
        :class:`TypeError`.

        :param other: второй товар для сложения.
        :return: общая стоимость двух товаров с учётом количества.
        :raises TypeError: если второй товар относится к другому классу.
        """
        if type(self) is not type(other):
            raise TypeError("Складывать можно только товары одного и того же класса")

        return self.price * self.quantity + other.price * other.quantity
