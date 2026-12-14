"""Миксин, печатающий в консоль информацию о создании объекта."""

from typing import Any


class ReprMixin:
    """При создании объекта печатает его класс, параметры и сам объект.

    Миксин рассчитан на множественное наследование и ставится первым в списке
    базовых классов: ``class Product(ReprMixin, BaseProduct)``. Тогда его
    ``__init__`` вызывается первым, а через ``super().__init__()`` передаёт
    управление дальше — в конструктор основного класса или следующего миксина.

    В ``__repr__`` используются только поля, которые есть у любого товара,
    поэтому миксин не зависит от конкретного наследника.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Напечатать параметры создания объекта и продолжить инициализацию.

        :param args: позиционные аргументы конструктора основного класса.
        :param kwargs: именованные аргументы конструктора основного класса.
        """
        params = ", ".join([repr(arg) for arg in args] + [f"{key}={value!r}" for key, value in kwargs.items()])
        print(f"Создан объект {type(self).__name__}({params})")
        super().__init__(*args, **kwargs)

    def __repr__(self) -> str:
        """Вернуть строку с классом объекта и его основными параметрами."""
        return (
            f"{type(self).__name__}("
            f"name={getattr(self, 'name', None)!r}, "
            f"description={getattr(self, 'description', None)!r}, "
            f"price={getattr(self, 'price', None)!r}, "
            f"quantity={getattr(self, 'quantity', None)!r})"
        )
