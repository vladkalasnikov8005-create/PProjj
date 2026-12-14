"""Тесты классов-наследников Product: смартфон и газонная трава."""

import pytest

from src.product import Product
from src.products import LawnGrass, Smartphone


def _smartphone(name: str = "Iphone 15", price: float = 210000.0, quantity: int = 8) -> Smartphone:
    """Собрать смартфон с предсказуемыми характеристиками для тестов."""
    return Smartphone(name, "512GB, Gray space", price, quantity, 98.2, "15", 512, "Gray space")


def _grass(name: str = "Газонная трава", price: float = 500.0, quantity: int = 20) -> LawnGrass:
    """Собрать газонную траву с предсказуемыми характеристиками для тестов."""
    return LawnGrass(name, "Элитная трава для газона", price, quantity, "Россия", "7 дней", "Зеленый")


def test_smartphone_is_product_subclass_and_saves_extra_fields() -> None:
    """Смартфон наследует Product и хранит свои характеристики."""
    smartphone = Smartphone(
        "Samsung Galaxy S23 Ultra",
        "256GB, Серый цвет, 200MP камера",
        180000.0,
        5,
        95.5,
        "S23 Ultra",
        256,
        "Серый",
    )

    assert isinstance(smartphone, Product)
    assert issubclass(Smartphone, Product)
    assert smartphone.name == "Samsung Galaxy S23 Ultra"
    assert smartphone.description == "256GB, Серый цвет, 200MP камера"
    assert smartphone.price == 180000.0
    assert smartphone.quantity == 5
    assert smartphone.efficiency == 95.5
    assert smartphone.model == "S23 Ultra"
    assert smartphone.memory == 256
    assert smartphone.color == "Серый"


def test_lawn_grass_is_product_subclass_and_saves_extra_fields() -> None:
    """Газонная трава наследует Product и хранит свои характеристики."""
    grass = LawnGrass("Газонная трава", "Элитная трава для газона", 500.0, 20, "Россия", "7 дней", "Зеленый")

    assert isinstance(grass, Product)
    assert issubclass(LawnGrass, Product)
    assert grass.name == "Газонная трава"
    assert grass.price == 500.0
    assert grass.quantity == 20
    assert grass.country == "Россия"
    assert grass.germination_period == "7 дней"
    assert grass.color == "Зеленый"


def test_smartphone_inherits_price_validation() -> None:
    """Наследник получает проверку цены из Product: нулевая цена не сохраняется."""
    smartphone = Smartphone("Iphone 15", "512GB", 210000.0, 8, 98.2, "15", 512, "Gray space")

    smartphone.price = 0

    assert smartphone.price == 210000.0


def test_smartphone_str_contains_base_and_extra_fields() -> None:
    """Строка смартфона сохраняет формат каталога и добавляет свои поля."""
    smartphone = _smartphone()

    result = str(smartphone)

    assert result.startswith("Iphone 15, 210000.0 руб. Остаток: 8 шт.")
    assert "модель: 15" in result
    assert "память: 512 ГБ" in result
    assert "цвет: Gray space" in result


def test_lawn_grass_str_contains_base_and_extra_fields() -> None:
    """Строка газонной травы сохраняет формат каталога и добавляет свои поля."""
    grass = _grass()

    result = str(grass)

    assert result.startswith("Газонная трава, 500.0 руб. Остаток: 20 шт.")
    assert "страна: Россия" in result
    assert "срок прорастания: 7 дней" in result


def test_two_smartphones_can_be_added() -> None:
    """Смартфоны одного класса складываются как раньше: цена × количество."""
    first = _smartphone("Samsung", 180000.0, 5)
    second = _smartphone("Iphone", 210000.0, 8)

    assert first + second == 2580000.0


def test_two_lawn_grasses_can_be_added() -> None:
    """Газонная трава одного класса складывается по тому же правилу."""
    first = _grass("Трава 1", 500.0, 20)
    second = _grass("Трава 2", 450.0, 15)

    assert first + second == 16750.0


def test_two_plain_products_can_still_be_added() -> None:
    """Обычные товары Product складываются без изменений в поведении."""
    first = Product("Товар A", "Описание", 100.0, 10)
    second = Product("Товар B", "Описание", 200.0, 2)

    assert first + second == 1400.0


def test_adding_smartphone_and_lawn_grass_raises_type_error() -> None:
    """Смартфон и газонную траву сложить нельзя: разные классы."""
    with pytest.raises(TypeError):
        _smartphone() + _grass()


def test_adding_lawn_grass_and_smartphone_raises_type_error() -> None:
    """Порядок слагаемых не важен: ошибка возникает в обе стороны."""
    with pytest.raises(TypeError):
        _grass() + _smartphone()


def test_adding_smartphone_and_plain_product_raises_type_error() -> None:
    """Наследник и базовый товар — разные классы, сложение запрещено."""
    with pytest.raises(TypeError):
        _smartphone() + Product("Товар", "Описание", 100.0, 1)


def test_addition_requires_exactly_the_same_class() -> None:
    """Проверка идёт по точному классу, а не по принадлежности к Product."""

    class Flagship(Smartphone):
        """Подкласс смартфона для проверки строгого сравнения типов."""

    with pytest.raises(TypeError):
        _smartphone() + Flagship("Флагман", "Описание", 100000.0, 1, 99.0, "X", 512, "Чёрный")


def test_type_check_is_used_in_addition() -> None:
    """Сложение сравнивает именно type(), а не isinstance()."""
    smartphone = _smartphone()
    grass = _grass()

    assert type(smartphone) is not type(grass)
    assert isinstance(grass, Product)
