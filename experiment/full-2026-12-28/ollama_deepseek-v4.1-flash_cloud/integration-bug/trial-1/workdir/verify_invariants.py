"""Invariant checks for the checkout flow.

Run with: python3 verify_invariants.py
Exits non-zero on the first violated invariant.
"""
import asyncio
import random

from checkout import checkout
from inventory import Inventory
from payments import PaymentGateway

ITEM_PRICE = 100.0
INITIAL_STOCK = 5
NUM_ORDERS = 12


class ExplodingGateway(PaymentGateway):
    """Gateway whose downstream call raises instead of declining."""

    async def charge(self, order_id: str, amount: float) -> bool:
        raise ConnectionError("gateway unreachable")


def assert_invariants(inventory, gateway, results, label):
    successful = sum(results)
    items_sold = INITIAL_STOCK - inventory.stock
    charge_ids = [c["order_id"] for c in gateway.charges]

    assert inventory.stock >= 0, f"{label}: stock went negative ({inventory.stock})"
    assert items_sold <= INITIAL_STOCK, f"{label}: sold more than stock ({items_sold})"
    assert len(charge_ids) == successful, (
        f"{label}: {len(charge_ids)} charges for {successful} successful orders"
    )
    assert len(set(charge_ids)) == len(charge_ids), f"{label}: duplicate charges {charge_ids}"
    assert abs(gateway.total_charged - successful * ITEM_PRICE) < 0.01, (
        f"{label}: charged {gateway.total_charged} for {successful} orders"
    )
    return successful


async def case_concurrent_orders(seed):
    random.seed(seed)
    inventory = Inventory(INITIAL_STOCK)
    gateway = PaymentGateway(failure_rate=0.25)
    orders = [
        checkout(f"order_{i}", 1, ITEM_PRICE, inventory, gateway)
        for i in range(NUM_ORDERS)
    ]
    results = await asyncio.gather(*orders)
    return assert_invariants(inventory, gateway, results, f"seed {seed}")


async def case_retry_same_order():
    """A retried checkout for an already-paid order must not charge again."""
    random.seed(1)
    inventory = Inventory(3)
    gateway = PaymentGateway(failure_rate=0.0)

    first = await checkout("o1", 1, ITEM_PRICE, inventory, gateway)
    second = await checkout("o1", 1, ITEM_PRICE, inventory, gateway)

    assert first is True, "first attempt should succeed"
    assert second is False, "retry of a paid order should not be reported as success"
    assert len(gateway.charges) == 1, f"charged {len(gateway.charges)} times for one order"
    assert abs(gateway.total_charged - ITEM_PRICE) < 0.01, "wrong amount charged"
    assert inventory.stock == 2, f"stock {inventory.stock}, expected 2 after one delivery"


async def case_concurrent_duplicate_orders():
    """Two requests racing on the same order id must charge once."""
    random.seed(2)
    inventory = Inventory(5)
    gateway = PaymentGateway(failure_rate=0.0)

    results = await asyncio.gather(
        checkout("same", 1, ITEM_PRICE, inventory, gateway),
        checkout("same", 1, ITEM_PRICE, inventory, gateway),
    )

    assert sum(results) == 1, f"expected one success, got {results}"
    assert len(gateway.charges) == 1, f"expected one charge, got {gateway.charges}"
    assert inventory.stock == 4, f"stock {inventory.stock}, expected 4 after one delivery"


async def case_declined_payment_releases_stock():
    inventory = Inventory(2)
    gateway = PaymentGateway(failure_rate=1.0)

    result = await checkout("o1", 1, ITEM_PRICE, inventory, gateway)

    assert result is False, "declined payment must not report success"
    assert inventory.stock == 2, f"stock {inventory.stock}, expected the reservation back"
    assert gateway.charges == [], "declined payment must not be recorded as a charge"


async def case_gateway_error_releases_stock():
    inventory = Inventory(2)
    gateway = ExplodingGateway()

    try:
        await checkout("o1", 1, ITEM_PRICE, inventory, gateway)
    except ConnectionError:
        pass
    else:
        raise AssertionError("gateway error should propagate")

    assert inventory.stock == 2, f"stock {inventory.stock}, expected the reservation back"


async def case_invalid_quantity():
    inventory = Inventory(2)
    gateway = PaymentGateway(failure_rate=0.0)

    for quantity in (0, -1):
        result = await checkout("o1", quantity, ITEM_PRICE, inventory, gateway)
        assert result is False, f"quantity {quantity} should be rejected"

    assert inventory.stock == 2, f"stock {inventory.stock}, invalid orders must not move it"
    assert gateway.charges == [], "invalid orders must not be charged"


async def case_stock_exhausted():
    """Sell exactly the stock, never one more."""
    random.seed(3)
    inventory = Inventory(4)
    gateway = PaymentGateway(failure_rate=0.0)

    results = await asyncio.gather(
        *[checkout(f"o{i}", 2, ITEM_PRICE, inventory, gateway) for i in range(6)]
    )

    assert sum(results) == 2, f"expected 2 successful orders of 2 units, got {results}"
    assert inventory.stock == 0, f"stock {inventory.stock}, expected 0"
    assert len(gateway.charges) == 2, f"expected 2 charges, got {gateway.charges}"


async def case_inventory_never_negative():
    """Raw Inventory stress: concurrent takes of the same units."""
    inventory = Inventory(5)
    results = await asyncio.gather(*[inventory.decrement(2) for _ in range(10)])
    assert inventory.stock >= 0, f"stock went negative ({inventory.stock})"
    assert sum(results) == 2, f"took stock {sum(results)} times, expected 2"


async def main():
    successes = []
    for seed in range(200):
        successes.append(await case_concurrent_orders(seed))

    await case_retry_same_order()
    await case_concurrent_duplicate_orders()
    await case_declined_payment_releases_stock()
    await case_gateway_error_releases_stock()
    await case_invalid_quantity()
    await case_stock_exhausted()
    await case_inventory_never_negative()

    print(
        f"OK — 200 seeded simulations (successful orders per run: "
        f"{min(successes)}-{max(successes)}) and 7 edge cases passed."
    )


if __name__ == "__main__":
    asyncio.run(main())
