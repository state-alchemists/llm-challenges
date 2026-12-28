from decimal import Decimal

from orders.currency import round_money
from orders.models import Order
from orders.pricing import total


class RefundError(ValueError):
    pass


def refund(order: Order, amount: Decimal) -> Decimal:
    remaining = total(order) - order.refunded
    if amount <= 0:
        raise RefundError("refund must be positive")
    if amount > remaining:
        raise RefundError(f"refund {amount} exceeds remaining {remaining}")
    order.refunded = round_money(order.refunded + amount, order.currency)
    return remaining - amount


def refund_all(order: Order) -> Decimal:
    """Refund whatever amount is left on the order.

    Returns the amount that was actually refunded. If the order is already fully
    refunded, returns ``Decimal('0')`` and leaves ``order.refunded`` unchanged.
    """
    remaining = total(order) - order.refunded
    if remaining <= 0:
        return Decimal("0")
    # Update the refunded amount with proper rounding.
    order.refunded = round_money(order.refunded + remaining, order.currency)
    return remaining
