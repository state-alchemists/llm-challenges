from decimal import Decimal

from orders.currency import round_money


def test_half_even_rounding_for_usd():
    assert round_money(Decimal("2.675"), "USD") == Decimal("2.68")


def test_kwd_keeps_three_places():
    assert round_money(Decimal("1.23456"), "KWD") == Decimal("1.235")
