"""Run the invoice steps listed in config/pipeline.toml, in order."""

import tomllib
from decimal import Decimal
from pathlib import Path

from billing import rounding, tax

CONFIG = Path(__file__).resolve().parent.parent / "config" / "pipeline.toml"
STEP_MODULES = (tax, rounding)


def _step(name: str):
    attr = name.replace("-", "_")
    for module in STEP_MODULES:
        if hasattr(module, attr):
            return getattr(module, attr)
    raise KeyError(f"unknown invoice step: {name}")


def run(amount: Decimal, config: Path = CONFIG) -> Decimal:
    steps = tomllib.loads(config.read_text())["invoice"]["steps"]
    for name in steps:
        amount = _step(name)(amount)
    return amount
