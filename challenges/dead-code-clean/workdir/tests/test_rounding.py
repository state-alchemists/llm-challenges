from decimal import Decimal

from billing.rounding import round_half_even
from billing.tax import add_vat


def test_half_even_rounds_ties_to_even():
    assert round_half_even(Decimal("0.125")) == Decimal("0.12")
    assert round_half_even(Decimal("0.135")) == Decimal("0.14")


def test_add_vat():
    assert add_vat(Decimal("100")) == Decimal("111.00")
