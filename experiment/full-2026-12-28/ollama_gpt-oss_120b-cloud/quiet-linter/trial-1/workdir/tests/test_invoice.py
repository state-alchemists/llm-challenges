import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from billing.invoice import Customer, Line, invoice_total  # noqa: E402


def test_regular_customer_pays_subtotal_plus_tax():
    assert invoice_total([Line(10.0, 2)], Customer("ana")) == 22.0
