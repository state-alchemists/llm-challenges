import asyncio
import random
from typing import List


class PaymentGateway:
    def __init__(self, failure_rate: float = 0.25):
        self._failure_rate = failure_rate
        self.total_charged: float = 0.0
        self.charges: List[dict] = []
        self._lock = asyncio.Lock()
        # order_id -> amount successfully charged. The key is the idempotency
        # key: an order_id can appear here at most once, so a retried or
        # duplicated charge call can never bill the customer twice.
        self._charged_orders: dict = {}

    async def charge(self, order_id: str, amount: float) -> bool:
        async with self._lock:
            if order_id in self._charged_orders:
                return True
        await asyncio.sleep(0.03)
        if random.random() < self._failure_rate:
            return False
        async with self._lock:
            # Re-check under the lock: a concurrent call for the same order may
            # have completed while this one was sleeping.
            if order_id in self._charged_orders:
                return True
            self.total_charged += amount
            self.charges.append({"order_id": order_id, "amount": amount})
            self._charged_orders[order_id] = amount
            return True

    async def is_charged(self, order_id: str) -> bool:
        """True if this order_id already holds a successful charge."""
        async with self._lock:
            return order_id in self._charged_orders
