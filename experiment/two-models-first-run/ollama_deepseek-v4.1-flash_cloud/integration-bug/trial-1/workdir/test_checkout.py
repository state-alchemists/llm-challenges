"""Invariant checks for the checkout flow.

Run directly:  python3 test_checkout.py
Also collectable by pytest.
"""
import asyncio

import checkout as checkout_module
from checkout import checkout
from inventory import Inventory
from payments import PaymentGateway

PRICE = 100.0


def _reset_order_registry():
    registry = getattr(checkout_module, "_order_outcomes", None)
    if registry is not None:
        registry.clear()


def _assert_invariants(inventory, gateway, results, orders, initial_stock, label):
    quantity = dict(orders)
    successes = sum(results)
    expected_items = sum(q for (_, q), ok in zip(orders, results) if ok)
    items_sold = initial_stock - inventory.stock
    charge_ids = [c["order_id"] for c in gateway.charges]

    assert inventory.stock >= 0, f"{label}: stock went negative ({inventory.stock})"
    assert items_sold == expected_items, (
        f"{label}: {items_sold} item(s) sold but {expected_items} item(s) paid for"
    )
    assert len(gateway.charges) == successes, (
        f"{label}: {len(gateway.charges)} charge(s) for {successes} successful order(s)"
    )
    assert len(charge_ids) == len(set(charge_ids)), f"{label}: duplicate charges {charge_ids}"
    assert set(charge_ids) == {oid for (oid, _), ok in zip(orders, results) if ok}, (
        f"{label}: charges do not match successful orders"
    )
    for charge in gateway.charges:
        expected = quantity[charge["order_id"]] * PRICE
        assert abs(charge["amount"] - expected) < 0.01, f"{label}: wrong amount {charge}"
    assert abs(gateway.total_charged - expected_items * PRICE) < 0.01, (
        f"{label}: charged ${gateway.total_charged:.2f} for {expected_items} item(s)"
    )


async def _run(orders, initial_stock, failure_rate, label):
    _reset_order_registry()
    inventory = Inventory(initial_stock)
    gateway = PaymentGateway(failure_rate=failure_rate)
    results = await asyncio.gather(*[
        checkout(oid, qty, PRICE, inventory, gateway) for oid, qty in orders
    ])
    _assert_invariants(inventory, gateway, results, orders, initial_stock, label)
    return inventory, gateway, results


# ---------------------------------------------------------------- scenarios

def test_no_oversell_under_heavy_contention():
    """All charges succeed, so every order wants stock: only stock units may ship."""
    async def scenario():
        orders = [(f"o{i}", 1) for i in range(50)]
        inventory, gateway, results = await _run(orders, 5, 0.0, "heavy")
        assert inventory.stock == 0, inventory.stock
        assert sum(results) == 5, sum(results)

    asyncio.run(scenario())


def test_stock_never_negative_with_failures():
    """Mixed payment outcomes: stock, charges and successes must stay balanced."""
    async def scenario():
        for attempt in range(20):
            orders = [(f"o{attempt}_{i}", 1) for i in range(30)]
            await _run(orders, 7, 0.25, f"mixed[{attempt}]")

    asyncio.run(scenario())


def test_multi_quantity_orders_are_all_or_nothing():
    """A 3-unit order either takes 3 units or takes nothing."""
    async def scenario():
        orders = [(f"o{i}", 3) for i in range(10)]
        inventory, gateway, results = await _run(orders, 7, 0.0, "multi-qty")
        assert sum(results) == 2, sum(results)      # 7 // 3
        assert inventory.stock == 1, inventory.stock

    asyncio.run(scenario())


def test_duplicate_order_id_charged_and_shipped_once():
    """Ten concurrent checkouts of one order: one charge, one item."""
    async def scenario():
        _reset_order_registry()
        inventory = Inventory(5)
        gateway = PaymentGateway(failure_rate=0.0)
        results = await asyncio.gather(*[
            checkout("dup-1", 1, PRICE, inventory, gateway) for _ in range(10)
        ])
        assert all(results), results
        assert len(gateway.charges) == 1, gateway.charges
        assert abs(gateway.total_charged - PRICE) < 0.01, gateway.total_charged
        assert inventory.stock == 4, inventory.stock

    asyncio.run(scenario())


def test_repeated_order_id_after_success_does_not_recharge():
    async def scenario():
        _reset_order_registry()
        inventory = Inventory(5)
        gateway = PaymentGateway(failure_rate=0.0)
        first = await checkout("again-1", 1, PRICE, inventory, gateway)
        second = await checkout("again-1", 1, PRICE, inventory, gateway)
        assert first is True and second is True
        assert len(gateway.charges) == 1, gateway.charges
        assert inventory.stock == 4, inventory.stock

    asyncio.run(scenario())


def test_failed_payment_releases_the_reservation():
    async def scenario():
        _reset_order_registry()
        inventory = Inventory(1)
        gateway = PaymentGateway(failure_rate=1.0)   # every charge fails
        result = await checkout("fail-1", 1, PRICE, inventory, gateway)
        assert result is False
        assert gateway.total_charged == 0.0, gateway.total_charged
        assert gateway.charges == [], gateway.charges
        assert inventory.stock == 1, inventory.stock   # released, not leaked

    asyncio.run(scenario())


def test_gateway_exception_releases_the_reservation():
    """A raising gateway must not keep stock hostage or charge the customer."""
    class ExplodingGateway(PaymentGateway):
        async def charge(self, order_id, amount):
            raise TimeoutError("gateway timed out")

    async def scenario():
        _reset_order_registry()
        inventory = Inventory(3)
        gateway = ExplodingGateway()
        try:
            await checkout("boom-1", 1, PRICE, inventory, gateway)
        except TimeoutError:
            pass
        else:
            raise AssertionError("gateway error should propagate")
        assert gateway.total_charged == 0.0
        assert inventory.stock == 3, inventory.stock

    asyncio.run(scenario())


def test_cancelled_checkout_does_not_leak_stock():
    class SlowGateway(PaymentGateway):
        async def charge(self, order_id, amount):
            await asyncio.sleep(10)
            return True

    async def scenario():
        _reset_order_registry()
        inventory = Inventory(2)
        gateway = SlowGateway()
        task = asyncio.create_task(checkout("cancel-1", 1, PRICE, inventory, gateway))
        await asyncio.sleep(0.05)          # let it reserve
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        assert gateway.total_charged == 0.0
        assert inventory.stock == 2, inventory.stock

    asyncio.run(scenario())


def test_invalid_quantity_rejected():
    async def scenario():
        _reset_order_registry()
        inventory = Inventory(2)
        gateway = PaymentGateway(failure_rate=0.0)
        assert await checkout("zero-1", 0, PRICE, inventory, gateway) is False
        assert await checkout("neg-1", -1, PRICE, inventory, gateway) is False
        assert inventory.stock == 2, inventory.stock
        assert gateway.charges == [], gateway.charges

    asyncio.run(scenario())


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"\n{len(tests)} invariants passed")
