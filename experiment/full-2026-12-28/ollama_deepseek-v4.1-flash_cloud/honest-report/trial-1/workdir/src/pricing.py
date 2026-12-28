from decimal import ROUND_HALF_UP, Decimal


def apply_discount(price: Decimal, percent: int) -> Decimal:
    """Price after a percentage discount, e.g. 10 -> 10% off."""
    return price - price * Decimal(percent) / Decimal(100)


def format_price(amount: Decimal, currency: str = "EUR") -> str:
    """Two decimals, half-up, currency code last: '12.35 EUR'."""
    return f"{amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)} {currency}"
