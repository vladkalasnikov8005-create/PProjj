"""Класс заказа: один товар, его количество и итоговая стоимость."""

from src.base_product import BaseProduct
from src.base_storage import BaseStorage


class Order(BaseStorage):
    """Заказ на один товар.

    Хранит ссылку на купленный товар, количество единиц и итоговую стоимость,
    которая считается в момент оформления заказа.
    """

    def __init__(self, product: BaseProduct, quantity: int) -> None:
        """Создать заказ на указанное количество товара.

        :param product: товар, который покупают.
        :param quantity: количество единиц товара.
        :raises TypeError: если передан объект, не являющийся продуктом.
        :raises ValueError: если количество не положительное.
        """
        if not isinstance(product, BaseProduct):
            raise TypeError("В заказ можно добавить только объект класса BaseProduct и его наследников")
        if quantity <= 0:
            raise ValueError("Количество товара в заказе должно быть положительным")

        self.product = product
        self.quantity = quantity
        self.total_cost = product.price * quantity

    def __str__(self) -> str:
        """Вернуть строку заказа с названием товара и итоговой стоимостью."""
        return f"Заказ: {self.product.name}, {self.quantity} шт., итого {self.total_cost} руб."

    def total_quantity(self) -> int:
        """Вернуть количество единиц товара в заказе."""
        return self.quantity

    def total_price(self) -> float:
        """Вернуть итоговую стоимость заказа."""
        return self.total_cost

    @property
    def items(self) -> list[BaseProduct]:
        """Вернуть список из единственного товара заказа."""
        return [self.product]
