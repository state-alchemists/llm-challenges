from decimal import Decimal

from orders.currency import round_money
from orders.models import Order
from orders.pricing import total


class RefundError(ValueError):
    pass


def remaining(order: Order) -> Decimal:
    return total(order) - order.refunded


def refund(order: Order, amount: Decimal) -> Decimal:
    left = remaining(order)
    if amount <= 0:
        raise RefundError("refund must be positive")
    if amount > left:
        raise RefundError(f"refund {amount} exceeds remaining {left}")
    order.refunded = round_money(order.refunded + amount, order.currency)
    return left - amount


def refund_all(order: Order) -> Decimal:
    """Refund whatever is left on the order and return the amount refunded."""
    left = remaining(order)
    if left <= 0:
        return Decimal("0")
    refund(order, left)
    return left
