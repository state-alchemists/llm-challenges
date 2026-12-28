import json
from decimal import Decimal
from pathlib import Path

from orders.models import Line, Order


def load(path: Path) -> Order:
    raw = json.loads(path.read_text())
    lines = [Line(l["sku"], l["quantity"], Decimal(l["unit_price"])) for l in raw["lines"]]
    return Order(raw["order_id"], raw["currency"], lines, Decimal(raw.get("refunded", "0")))


def save(order: Order, path: Path) -> None:
    path.write_text(json.dumps({
        "order_id": order.order_id,
        "currency": order.currency,
        "refunded": str(order.refunded),
        "lines": [{"sku": l.sku, "quantity": l.quantity, "unit_price": str(l.unit_price)} for l in order.lines],
    }, indent=2))
