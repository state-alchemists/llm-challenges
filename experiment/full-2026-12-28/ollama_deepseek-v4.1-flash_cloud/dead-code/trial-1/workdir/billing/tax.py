"""Tax steps for invoice totals."""

from decimal import Decimal

VAT = Decimal("1.11")


def add_vat(amount: Decimal) -> Decimal:
    return amount * VAT
