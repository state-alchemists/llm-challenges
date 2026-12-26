import asyncio
import random
import threading
from typing import List


class PaymentGateway:
    def __init__(self, failure_rate: float = 0.25):
        self._failure_rate = failure_rate
        self.total_charged: float = 0.0
        self.charges: List[dict] = []
        self._charged_orders: set = set()
        self._in_flight: set = set()
        self._lock = threading.Lock()

    def was_charged(self, order_id: str) -> bool:
        """True if this order has already been charged successfully."""
        return order_id in self._charged_orders

    def claim(self, order_id: str) -> bool:
        """Atomically take ownership of an order before any stock is reserved.

        Returns False when the order is already settled or already being
        processed, so duplicate/concurrent requests for the same order cannot
        each take their own unit of stock. Must be paired with
        `release_claim` on every path that does not end in a charge.
        """
        with self._lock:
            if order_id in self._charged_orders or order_id in self._in_flight:
                return False
            self._in_flight.add(order_id)
            return True

    def release_claim(self, order_id: str) -> None:
        """Give up an unsettled claim so the order may be retried."""
        with self._lock:
            self._in_flight.discard(order_id)

    async def charge(self, order_id: str, amount: float) -> bool:
        await asyncio.sleep(0.03)
        with self._lock:
            # Idempotent by order_id: a replayed charge for an order that has
            # already been paid reports success without charging again.
            if order_id in self._charged_orders:
                return True
            if random.random() < self._failure_rate:
                return False
            self.total_charged += amount
            self.charges.append({"order_id": order_id, "amount": amount})
            self._charged_orders.add(order_id)
            return True
