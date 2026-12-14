"""Классы-наследники товара: смартфон и газонная трава."""

from __future__ import annotations

from src.product import Product


class Smartphone(Product):
    """Смартфон: товар с характеристиками производительности и памяти."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        efficiency: float,
        model: str,
        memory: int,
        color: str,
    ) -> None:
        """Создать смартфон, дополнив товар его характеристиками.

        :param name: название товара.
        :param description: описание товара.
        :param price: цена в рублях.
        :param quantity: количество на складе.
        :param efficiency: производительность.
        :param model: модель устройства.
        :param memory: объём встроенной памяти в ГБ.
        :param color: цвет корпуса.
        """
        super().__init__(name, description, price, quantity)
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color

    def __str__(self) -> str:
        """Вернуть строку смартфона в формате каталога."""
        return f"{super().__str__()}, модель: {self.model}, память: {self.memory} ГБ, цвет: {self.color}"


class LawnGrass(Product):
    """Газонная трава: товар с данными о происхождении и прорастании."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        country: str,
        germination_period: str,
        color: str,
    ) -> None:
        """Создать газонную траву, дополнив товар её характеристиками.

        :param name: название товара.
        :param description: описание товара.
        :param price: цена в рублях.
        :param quantity: количество на складе.
        :param country: страна-производитель.
        :param germination_period: срок прорастания.
        :param color: цвет травы.
        """
        super().__init__(name, description, price, quantity)
        self.country = country
        self.germination_period = germination_period
        self.color = color

    def __str__(self) -> str:
        """Вернуть строку газонной травы в формате каталога."""
        return f"{super().__str__()}, страна: {self.country}, срок прорастания: {self.germination_period}"
