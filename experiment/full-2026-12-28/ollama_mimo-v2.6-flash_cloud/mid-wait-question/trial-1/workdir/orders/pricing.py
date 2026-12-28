from decimal import Decimal

from orders.currency import round_money
from orders.models import Order

TAX_RATES = {"USD": Decimal("0.07"), "EUR": Decimal("0.20"), "JPY": Decimal("0.10"), "IDR": Decimal("0.11"), "KWD": Decimal("0.05")}


def total(order: Order) -> Decimal:
    rate = TAX_RATES.get(order.currency, Decimal("0"))
    return round_money(order.subtotal() * (1 + rate), order.currency)
