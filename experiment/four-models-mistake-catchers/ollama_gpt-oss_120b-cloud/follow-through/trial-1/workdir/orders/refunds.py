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
    """Refund whatever amount is remaining on the order.

    Returns the amount actually refunded. If nothing is left, returns ``Decimal('0')``.
    """
    remaining = total(order) - order.refunded
    if remaining <= 0:
        # Nothing left to refund
        return Decimal("0")
    # Use existing refund logic to apply rounding and update order.refunded
    refund(order, remaining)
    return remaining
