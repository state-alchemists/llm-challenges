import asyncio
import random
from typing import Dict, List, Set


class PaymentGateway:
    def __init__(self, failure_rate: float = 0.25):
        self._failure_rate = failure_rate
        self.total_charged: float = 0.0
        self.charges: List[dict] = []
        self._charged_orders: Set[str] = set()
        self._order_locks: Dict[str, asyncio.Lock] = {}

    async def charge(self, order_id: str, amount: float) -> bool:
        await asyncio.sleep(0.03)
        if random.random() < self._failure_rate:
            return False
        self.total_charged += amount
        self.charges.append({"order_id": order_id, "amount": amount})
        return True

    async def charge_once(self, order_id: str, amount: float) -> bool:
        """Charge `order_id` at most once, even under concurrency.

        Returns True only for the call that actually took the money. A later
        call — a retried checkout, or a duplicate request racing the first —
        returns False without charging, so one order can never be billed
        twice. A charge that was declined is not recorded, so a retry after a
        failure is still allowed.
        """
        if order_id in self._charged_orders:
            return False

        async with self._order_locks.setdefault(order_id, asyncio.Lock()):
            if order_id in self._charged_orders:
                return False
            charged = await self.charge(order_id, amount)
            if charged:
                self._charged_orders.add(order_id)
            return charged
