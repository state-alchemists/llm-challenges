from decimal import Decimal

from pricing import apply_discount, format_price


def test_ten_percent_discount():
    assert apply_discount(Decimal("200"), 10) == Decimal("180")


def test_zero_discount_keeps_price():
    assert apply_discount(Decimal("19.99"), 0) == Decimal("19.99")


def test_format_rounds_half_up_to_cents():
    assert format_price(Decimal("12.345")) == "12.35 EUR"


def test_format_custom_currency():
    assert format_price(Decimal("3"), "USD") == "3.00 USD"
