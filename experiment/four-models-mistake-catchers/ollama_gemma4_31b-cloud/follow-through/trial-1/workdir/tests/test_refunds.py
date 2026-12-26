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


def test_refund_all_refunds_everything():
    order = _order()
    # Total is 107.00 (100 + 7% tax)
    amount = refund_all(order)
    assert amount == Decimal("107.00")
    assert order.refunded == Decimal("107.00")
    # Further refunds should fail
    with pytest.raises(RefundError):
        refund(order, Decimal("0.01"))


def test_refund_all_already_fully_refunded():
    order = _order()
    refund_all(order)
    # Second call should return 0 and not crash
    assert refund_all(order) == Decimal("0")

