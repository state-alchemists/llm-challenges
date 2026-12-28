from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal

MINOR_UNITS = {"USD": 2, "EUR": 2, "JPY": 0, "IDR": 0, "KWD": 3}


def round_money(amount: Decimal, currency: str) -> Decimal:
    places = MINOR_UNITS.get(currency, 2)
    quantum = Decimal(1).scaleb(-places)
    return amount.quantize(quantum, rounding=ROUND_HALF_EVEN)


def round_legacy(amount: Decimal, currency: str) -> Decimal:
    """Round half-up, as amounts were rounded before the half-even switch."""
    places = MINOR_UNITS.get(currency, 2)
    return amount.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
