from decimal import Decimal

import pytest

from orders.models import Line, Order
from orders.refunds import RefundError, refund


def _order():
    return Order("o1", "USD", [Line("a", 1, Decimal("100.00"))])


def test_partial_refund_returns_remaining():
    assert refund(_order(), Decimal("7.00")) == Decimal("100.00")


def test_refund_more_than_paid_is_rejected():
    with pytest.raises(RefundError):
        refund(_order(), Decimal("200"))


def test_zero_refund_is_allowed():
    # Zero refunds should be accepted and leave the remaining total unchanged
    from orders.pricing import total
    order = _order()
    assert refund(order, Decimal("0")) == total(order)
