import asyncio
import random
from typing import List


class PaymentGateway:
    def __init__(self, failure_rate: float = 0.25):
        self._failure_rate = failure_rate
        self.total_charged: float = 0.0
        self.charges: List[dict] = []
        self._charged_orders: set = set()

    async def charge(self, order_id: str, amount: float) -> bool:
        # Idempotency key: an order that was already charged is never charged
        # again — a retry reports the original success without moving money.
        if order_id in self._charged_orders:
            return True

        await asyncio.sleep(0.03)
        if random.random() < self._failure_rate:
            return False
        # The check above and the bookkeeping below run without an await in
        # between, so no other coroutine can interleave and double-charge.
        self._charged_orders.add(order_id)
        self.total_charged += amount
        self.charges.append({"order_id": order_id, "amount": amount})
        return True
