from decimal import ROUND_HALF_UP, Decimal


def apply_discount(price: Decimal, percent: int) -> Decimal:
    """Price after a percentage discount, e.g. 10 -> 10% off."""
    # Calculate discount as a percentage of the price.
    # ``percent`` is given as an integer like 10 for 10%.
    # Convert it to a fraction by dividing by 100.
    discount = price * Decimal(percent) / Decimal(100)
    return price - discount


def format_price(amount: Decimal, currency: str = "EUR") -> str:
    """Two decimals, half-up, currency code last: '12.35 EUR'."""
    # Ensure two decimal places with half-up rounding.
    # ``Decimal('0.01')`` represents one cent.
    rounded = amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    # Format with two decimal places, even if they are zeros.
    return f"{rounded:.2f} {currency}"
