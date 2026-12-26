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


def test_zero_refund_is_rejected():
    with pytest.raises(RefundError):
        refund(_order(), Decimal("0"))


def test_refund_all_refunds_remaining():
    order = _order()
    # total for this order is 100.00 USD, no refunds yet
    refunded = refund_all(order)
    assert refunded == total(order)
    # After refund_all, order.refunded should equal total
    assert order.refunded == total(order)

def test_refund_all_on_fully_refunded_returns_zero():
    order = _order()
    # First refund all
    _ = refund_all(order)
    # Second call should return 0 and not change
    second = refund_all(order)
    assert second == Decimal("0")
    assert order.refunded == total(order)
