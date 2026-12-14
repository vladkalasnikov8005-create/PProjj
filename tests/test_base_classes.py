"""Тесты абстрактного класса BaseProduct, миксина ReprMixin и заказа Order."""

import pytest

from src.base_product import BaseProduct
from src.base_storage import BaseStorage
from src.category import Category
from src.order import Order
from src.product import Product
from src.products import LawnGrass, Smartphone
from src.repr_mixin import ReprMixin


def _smartphone() -> Smartphone:
    """Собрать смартфон с предсказуемыми характеристиками."""
    return Smartphone("Iphone 15", "512GB, Gray space", 210000.0, 8, 98.2, "15", 512, "Gray space")


def _grass() -> LawnGrass:
    """Собрать газонную траву с предсказуемыми характеристиками."""
    return LawnGrass("Газонная трава", "Элитная трава для газона", 500.0, 20, "Россия", "7 дней", "Зеленый")


def test_base_product_is_abstract() -> None:
    """Базовый продукт нельзя создать напрямую: он абстрактный."""
    with pytest.raises(TypeError):
        BaseProduct("Товар", "Описание", 100.0, 1)  # type: ignore[abstract]


def test_base_product_declares_abstract_methods() -> None:
    """В абстрактном классе объявлены обязательные методы товара."""
    assert "__str__" in BaseProduct.__abstractmethods__
    assert "__add__" in BaseProduct.__abstractmethods__


def test_product_inherits_base_product() -> None:
    """Product наследуется от BaseProduct и реализует его абстракции."""
    assert issubclass(Product, BaseProduct)
    assert Product.__abstractmethods__ == frozenset()


def test_products_have_expected_mro() -> None:
    """Цепочка наследования: Product -> ReprMixin -> BaseProduct -> ABC."""
    assert [cls.__name__ for cls in Product.__mro__[:4]] == ["Product", "ReprMixin", "BaseProduct", "ABC"]


def test_smartphone_and_lawn_grass_inherit_from_product_only() -> None:
    """Смартфон и трава наследуются именно от Product, а не от BaseProduct напрямую."""
    assert Smartphone.__bases__ == (Product,)
    assert LawnGrass.__bases__ == (Product,)
    assert issubclass(Smartphone, BaseProduct)
    assert issubclass(LawnGrass, BaseProduct)


def test_custom_product_without_abstract_methods_cannot_be_created() -> None:
    """Наследник BaseProduct без реализации абстрактных методов не создаётся."""

    class IncompleteProduct(BaseProduct):
        """Наследник, который забыли дополнить методами."""

    with pytest.raises(TypeError):
        IncompleteProduct("Товар", "Описание", 100.0, 1)  # type: ignore[abstract]


def test_repr_mixin_prints_class_and_parameters(capsys: pytest.CaptureFixture[str]) -> None:
    """Миксин печатает класс и параметры так же, как в примере задания."""
    Product("Продукт1", "Описание продукта", 1200, 10)

    captured = capsys.readouterr().out

    assert captured == "Создан объект Product('Продукт1', 'Описание продукта', 1200, 10)\n"


def test_repr_mixin_prints_subclass_name(capsys: pytest.CaptureFixture[str]) -> None:
    """Для наследника печатается имя наследника, а не Product."""
    _smartphone()

    captured = capsys.readouterr().out

    assert captured.startswith("Создан объект Smartphone('Iphone 15'")
    assert "210000.0" in captured


def test_repr_mixin_accepts_keyword_arguments(capsys: pytest.CaptureFixture[str]) -> None:
    """Конструктор работает и с именованными аргументами, печать при этом сохраняется."""
    product = Product(name="Кружка", description="Керамическая", price=350.0, quantity=4)

    captured = capsys.readouterr().out

    assert product.name == "Кружка"
    assert captured.startswith("Создан объект Product(")
    assert "Кружка" in captured


def test_repr_method_returns_readable_string() -> None:
    """__repr__ миксина показывает класс и основные параметры товара."""
    product = Product("Чай", "Чёрный", 450.0, 12)

    result = repr(product)

    assert result == "Product(name='Чай', description='Чёрный', price=450.0, quantity=12)"


def test_repr_mixin_is_first_in_bases() -> None:
    """Миксин стоит первым в списке базовых классов, иначе его __init__ не вызовется."""
    assert Product.__bases__[0] is ReprMixin


def test_fields_are_initialized_through_base_product() -> None:
    """Общие поля заполняет BaseProduct, а цена проходит проверку из Product."""
    product = Product("Чай", "Чёрный", 450.0, 12)

    assert product.name == "Чай"
    assert product.description == "Чёрный"
    assert product.price == 450.0
    assert product.quantity == 12


def test_order_calculates_total_cost() -> None:
    """Заказ хранит товар, количество и итоговую стоимость."""
    product = Product("Samsung Galaxy S23 Ultra", "256GB", 180000.0, 5)

    order = Order(product, 2)

    assert order.product is product
    assert order.quantity == 2
    assert order.total_cost == 360000.0
    assert order.total_quantity() == 2
    assert order.total_price() == 360000.0
    assert order.items == [product]


def test_order_str_contains_name_and_total() -> None:
    """Строка заказа содержит название товара и итоговую стоимость."""
    order = Order(_grass(), 3)

    result = str(order)

    assert "Газонная трава" in result
    assert "3 шт." in result
    assert "1500.0" in result


def test_order_rejects_non_product() -> None:
    """В заказ нельзя положить объект, не являющийся продуктом."""
    with pytest.raises(TypeError):
        Order("Not a product", 1)  # type: ignore[arg-type]


def test_order_rejects_non_positive_quantity() -> None:
    """Количество в заказе должно быть положительным."""
    with pytest.raises(ValueError):
        Order(Product("Чай", "Чёрный", 450.0, 12), 0)


def test_order_and_category_share_abstract_parent() -> None:
    """«Заказ» и «Категория» наследуются от общего абстрактного класса."""
    assert issubclass(Order, BaseStorage)
    assert issubclass(Category, BaseStorage)
    assert isinstance(Order(Product("Чай", "Чёрный", 450.0, 12), 2), BaseStorage)


def test_base_storage_declares_abstract_methods() -> None:
    """В общем родителе объявлены обязательные методы."""
    assert "total_quantity" in BaseStorage.__abstractmethods__
    assert "total_price" in BaseStorage.__abstractmethods__


def test_category_implements_storage_contract() -> None:
    """Категория считает суммарное количество и стоимость по всем товарам."""
    category = Category("Смартфоны", "Флагманы", [_smartphone(), _grass()])

    assert category.total_quantity() == 28
    assert category.total_price() == 210000.0 * 8 + 500.0 * 20
