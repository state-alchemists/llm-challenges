import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from billing.invoice import Customer, Line, invoice_total  # noqa: E402


def test_regular_customer_pays_subtotal_plus_tax():
    assert invoice_total([Line(10.0, 2)], Customer("ana")) == 22.0


def test_loyalty_customer_gets_discount_before_tax():
    # subtotal 20 -> 5% off = 19 -> +10% tax = 20.90
    assert invoice_total([Line(10.0, 2)], Customer("bo", loyalty=True)) == 20.9
