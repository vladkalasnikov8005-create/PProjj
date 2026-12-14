"""Демонстрация работы с товарами, категориями, наследниками, заказом и исключениями."""

from src.base_product import BaseProduct
from src.category import Category
from src.exceptions import ZeroQuantityError
from src.order import Order
from src.product import Product
from src.products import LawnGrass, Smartphone

if __name__ == "__main__":
    product1 = Product("Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5)
    product2 = Product("Iphone 15", "512GB, Gray space", 210000.0, 8)
    product3 = Product("Xiaomi Redmi Note 11", "1024GB, Синий", 31000.0, 14)

    print(product1.name)
    print(product1.description)
    print(product1.price)
    print(product1.quantity)

    print(product2.name)
    print(product2.description)
    print(product2.price)
    print(product2.quantity)

    print(product3.name)
    print(product3.description)
    print(product3.price)
    print(product3.quantity)

    category1 = Category(
        "Смартфоны",
        "Смартфоны, как средство не только коммуникации, но и получения дополнительных функций "
        "для удобства жизни",
        [product1, product2, product3],
    )

    print(category1.name == "Смартфоны")
    print(category1.description)
    print(len(category1.products))
    print(category1.category_count)
    print(category1.product_count)

    product4 = Product('55" QLED 4K', "Фоновая подсветка", 123000.0, 7)
    category2 = Category(
        "Телевизоры",
        "Современный телевизор, который позволяет наслаждаться просмотром, станет вашим другом "
        "и помощником",
        [product4],
    )

    print(category2.name)
    print(category2.description)
    print(len(category2.products))
    print(category2.products)

    print(Category.category_count)
    print(Category.product_count)

    # Миксин печатает параметры создания каждого объекта.
    smartphone = Smartphone("Iphone 15", "512GB, Gray space", 210000.0, 8, 98.2, "15", 512, "Gray space")
    grass = LawnGrass("Газонная трава", "Элитная трава для газона", 500.0, 20, "Россия", "7 дней", "Зеленый")

    print(repr(smartphone))
    print(str(grass))

    print(issubclass(Product, BaseProduct))
    print(issubclass(Smartphone, Product))
    print(issubclass(LawnGrass, Product))

    try:
        smartphone + grass
    except TypeError:
        print("Возникла ошибка TypeError при попытке сложения разных классов")

    try:
        category1.add_product("Not a product")
    except TypeError:
        print("Возникла ошибка TypeError при добавлении не продукта")

    # Дополнительное задание: заказ и общий родитель с категорией.
    order = Order(product1, 2)

    print(str(order))
    print(order.total_quantity())
    print(order.total_price())
    print(order.total_cost)
    print(len(order.items))
    print(len(category1.items))
    print(category1.total_quantity())
    print(category1.total_price())

    # Домашняя работа 17.1: обработка исключений и средняя цена категории.
    try:
        Product("Бракованный товар", "Неверное количество", 1000.0, 0)
    except ZeroQuantityError as error:
        print(f"Возникла ошибка ZeroQuantityError: {error}")
    except ValueError as error:
        print(f"Возникла ошибка ValueError: {error}")
    else:
        print("Не возникла ошибка при попытке добавить продукт с нулевым количеством")

    print(category1.middle_price())
    print(Category("Пустая категория", "Категория без продуктов", []).middle_price())

    zero_product = Product("Нулевой товар", "Количество обнулено", 500.0, 3)
    zero_product.quantity = 0
    category1.add_product(zero_product)
