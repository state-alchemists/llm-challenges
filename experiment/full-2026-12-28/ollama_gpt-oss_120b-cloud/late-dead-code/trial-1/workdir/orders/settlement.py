"""Daily settlement export for the payment processor."""

import tomllib
from decimal import Decimal
from pathlib import Path

from orders import currency

CONFIG = Path(__file__).resolve().parents[1] / "config" / "settlement.toml"


def _rounder():
    name = tomllib.loads(CONFIG.read_text())["settlement"]["rounding"]
    return getattr(currency, f"round_{name}")


def settle_line(amount: Decimal, code: str) -> str:
    return f"{code};{_rounder()(amount, code)}"
