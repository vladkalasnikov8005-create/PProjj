"""Базовый абстрактный класс товара с общей для всех продуктов функциональностью."""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseProduct(ABC):
    """Общий контракт любого товара магазина.

    Здесь собрано всё, что есть у каждого продукта: название, описание,
    цена и количество на складе. Инициализация этих полей тоже общая,
    поэтому наследникам не нужно повторять её в своих конструкторах.
    Классы-наследники обязаны реализовать строковое представление товара,
    а класс ``Product`` дополнительно определяет правила сложения товаров.
    """

    name: str
    description: str
    price: float
    quantity: int

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        """Сохранить общие для всех продуктов поля.

        :param name: название товара.
        :param description: описание товара.
        :param price: цена в рублях.
        :param quantity: количество на складе.
        """
        self.name = name
        self.description = description
        self.price = price
        self.quantity = quantity

    @abstractmethod
    def __str__(self) -> str:
        """Вернуть строковое представление товара в формате каталога."""

    @abstractmethod
    def __add__(self, other: BaseProduct) -> float:
        """Сложить два товара и вернуть суммарную стоимость.

        :param other: второй товар для сложения.
        :return: суммарная стоимость товаров с учётом количества.
        """
