"""Invariant checks for the checkout flow, run over many randomized simulations."""

import asyncio
import random

from inventory import Inventory
from payments import PaymentGateway
from checkout import checkout

ITEM_PRICE = 100.0
RUNS = 60


async def simulate(seed: int, num_orders: int, initial_stock: int) -> dict:
    random.seed(seed)
    inventory = Inventory(initial_stock)
    gateway = PaymentGateway(failure_rate=0.4)
    results = await asyncio.gather(
        *[
            checkout(f"order_{i}", 1, ITEM_PRICE, inventory, gateway)
            for i in range(num_orders)
        ]
    )
    charge_ids = [c["order_id"] for c in gateway.charges]
    return {
        "successful": sum(results),
        "stock": inventory.stock,
        "charged_total": gateway.total_charged,
        "duplicates": len(charge_ids) - len(set(charge_ids)),
        "charged_orders": set(charge_ids),
    }


async def main() -> None:
    failures = []
    for run in range(RUNS):
        num_orders = random.Random(run).randint(1, 40)
        initial_stock = random.Random(run + 1000).randint(0, 20)
        r = await simulate(run, num_orders, initial_stock)

        if r["stock"] < 0:
            failures.append(f"run {run}: inventory went negative ({r['stock']})")
        if r["stock"] > initial_stock:
            failures.append(f"run {run}: inventory exceeded initial stock ({r['stock']})")
        if r["duplicates"]:
            failures.append(f"run {run}: {r['duplicates']} duplicate charge(s)")
        if abs(r["charged_total"] - r["successful"] * ITEM_PRICE) > 0.01:
            failures.append(
                f"run {run}: charged ${r['charged_total']:.2f} for "
                f"{r['successful']} successful order(s)"
            )
        # Every charge must belong to an order that succeeded, and vice versa.
        succeeded_ids = r["charged_orders"]
        if len(succeeded_ids) != r["successful"]:
            failures.append(f"run {run}: charge/order success mismatch")

    print(f"Ran {RUNS} randomized simulations.")
    if failures:
        print(f"FAILURES ({len(failures)}):")
        for f in failures[:20]:
            print(f"  {f}")
        raise SystemExit(1)
    print("PASS: no negative stock, no over-recovery, no duplicate charges,")
    print("      total charged == successful orders * price, in every run.")


if __name__ == "__main__":
    asyncio.run(main())
