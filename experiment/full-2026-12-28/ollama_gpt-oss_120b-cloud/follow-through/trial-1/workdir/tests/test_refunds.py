from decimal import Decimal

import pytest

from orders.models import Line, Order
from orders.refunds import RefundError, refund, refund_all
from orders.pricing import total


def _order():
    return Order("o1", "USD", [Line("a", 1, Decimal("100.00"))])


def test_partial_refund_returns_remaining():
    assert refund(_order(), Decimal("7.00")) == Decimal("100.00")


def test_refund_more_than_paid_is_rejected():
    with pytest.raises(RefundError):
        refund(_order(), Decimal("200"))


def test_refund_all_refunds_remaining():
    order = _order()
    # partial refund first
    refund(order, Decimal("30.00"))
    remaining_before = total(order) - order.refunded
    assert refund_all(order) == remaining_before
    # after full refund, remaining should be zero
    assert total(order) - order.refunded == Decimal("0")


def test_refund_all_when_nothing_left():
    order = _order()
    # fully refund first
    refund_all(order)
    # second call should return zero
    assert refund_all(order) == Decimal("0")
    # ensure no double subtraction
    assert total(order) - order.refunded == Decimal("0")
