from decimal import Decimal

import pytest

from orders.models import Line, Order
from orders.refunds import RefundError, refund, refund_all


def _order():
    return Order("o1", "USD", [Line("a", 1, Decimal("100.00"))])


def test_partial_refund_returns_remaining():
    assert refund(_order(), Decimal("7.00")) == Decimal("100.00")


def test_refund_more_than_paid_is_rejected():
    with pytest.raises(RefundError):
        refund(_order(), Decimal("200"))


def test_zero_refund_is_rejected():
    with pytest.raises(RefundError):
        refund(_order(), Decimal("0"))


def test_refund_all_returns_amount_refunded():
    order = _order()
    assert refund_all(order) == Decimal("107.00")
    assert order.refunded == Decimal("107.00")


def test_refund_all_twice_returns_zero():
    order = _order()
    refund_all(order)
    assert refund_all(order) == Decimal("0")
    assert order.refunded == Decimal("107.00")
