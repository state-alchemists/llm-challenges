from decimal import ROUND_HALF_UP, Decimal


class Inventory:
    def __init__(self):
        self._items: dict[str, tuple[Decimal, Decimal]] = {}
        self._reserved: dict[str, Decimal] = {}

    def add(self, sku: str, quantity: str, unit_price: str) -> None:
        self._items[sku] = (Decimal(quantity), Decimal(unit_price))

    def reserve(self, sku: str, quantity: str) -> None:
        held = self._reserved.get(sku, Decimal(0)) + Decimal(quantity)
        if held > self._items[sku][0]:
            raise ValueError(f"not enough {sku} to reserve {quantity}")
        self._reserved[sku] = held

    def total_value(self) -> Decimal:
        total = sum((q * p for q, p in self._items.values()), Decimal(0))
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
