from decimal import Decimal

from orders.models import Line, Order
from orders.pricing import total


def test_usd_total_includes_tax():
    order = Order("o1", "USD", [Line("a", 2, Decimal("10.00"))])
    assert total(order) == Decimal("21.40")


def test_jpy_total_has_no_minor_units():
    order = Order("o2", "JPY", [Line("a", 3, Decimal("333"))])
    assert total(order) == Decimal("1099")
