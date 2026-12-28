"""Rounding steps for invoice totals."""

from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def round_half_even(amount: Decimal) -> Decimal:
    """Round to cents, ties to the even cent (banker's rounding)."""
    return amount.quantize(CENT, rounding=ROUND_HALF_EVEN)



