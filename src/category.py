"""Класс категории товаров с приватным списком продуктов."""

from typing import ClassVar

from src.base_storage import BaseStorage
from src.exceptions import ZeroQuantityError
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

        Перед добавлением проверяется количество: товар с нулевым количеством
        в категорию не попадает, а пользователь получает сообщения о результате
        операции в любом случае (дополнительное задание).

        :param product: товар, который добавляется в категорию.
        :raises TypeError: если передан объект, не являющийся продуктом.
        :raises ZeroQuantityError: если в товаре нулевое количество.
        """
        if not isinstance(product, Product):
            raise TypeError("В категорию можно добавлять только объекты класса Product и его наследников")

        try:
            if product.quantity <= 0:
                raise ZeroQuantityError
        except ZeroQuantityError as error:
            print(str(error))
        else:
            self.__products.append(product)
            Category.product_count += 1
            print(f"Товар {product.name} добавлен в категорию {self.name}")
        finally:
            print("Обработка добавления товара завершена")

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

    def middle_price(self) -> float:
        """Вернуть среднюю цену товаров категории.

        Складываются только цены товаров (без умножения на количество) и делятся
        на число товаров в категории. Для пустой категории деление на ноль
        перехватывается и возвращается ноль.
        """
        try:
            return sum(product.price for product in self.__products) / len(self.__products)
        except ZeroDivisionError:
            return 0
