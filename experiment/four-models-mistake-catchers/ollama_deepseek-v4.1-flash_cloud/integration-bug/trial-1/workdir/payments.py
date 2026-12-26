import asyncio
import random
from contextlib import asynccontextmanager
from enum import Enum
from typing import AsyncIterator, Dict, List


class ChargeOutcome(str, Enum):
    """Result of an idempotent charge attempt."""

    CHARGED = "charged"                  # this call moved the money
    ALREADY_CHARGED = "already_charged"  # a previous call already did; nothing moved
    FAILED = "failed"                    # the gateway declined; nothing moved


class PaymentGateway:
    def __init__(self, failure_rate: float = 0.25):
        self._failure_rate = failure_rate
        self.total_charged: float = 0.0
        self.charges: List[dict] = []
        # One lock per order id, so two concurrent attempts for the same order
        # cannot both get through, while different orders still run in parallel.
        self._order_locks: Dict[str, asyncio.Lock] = {}
        # Separate registry for the wider "process this whole order" guard, so
        # holding it never deadlocks against charge_once's own lock.
        self._order_guards: Dict[str, asyncio.Lock] = {}
        self._charged: Dict[str, float] = {}

    @asynccontextmanager
    async def order_guard(self, order_id: str) -> AsyncIterator[None]:
        """Serialize everything done for one order id, end to end.

        Concurrent attempts at the *same* order queue up here instead of each
        reserving stock and only then discovering they are duplicates. Attempts
        for different orders are unaffected.
        """
        lock = self._order_guards.get(order_id)
        if lock is None:
            lock = self._order_guards[order_id] = asyncio.Lock()
        async with lock:
            yield

    async def charge(self, order_id: str, amount: float) -> bool:
        """Raw, NON-idempotent charge: calling it twice charges twice.

        Kept for compatibility. Checkout goes through :meth:`charge_once`.
        """
        await asyncio.sleep(0.03)
        if random.random() < self._failure_rate:
            return False
        self._record(order_id, amount)
        return True

    async def charge_once(self, order_id: str, amount: float) -> ChargeOutcome:
        """Charge ``order_id`` at most once, even under concurrent calls.

        The per-order lock is held across the simulated gateway round trip, so
        a second attempt for the same order waits, then sees the recorded
        charge and reports ``ALREADY_CHARGED`` instead of moving money again.
        """
        async with self._lock_for(order_id):
            if order_id in self._charged:
                return ChargeOutcome.ALREADY_CHARGED

            await asyncio.sleep(0.03)
            if random.random() < self._failure_rate:
                return ChargeOutcome.FAILED

            self._record(order_id, amount)
            return ChargeOutcome.CHARGED

    async def is_charged(self, order_id: str) -> bool:
        """Whether ``order_id`` has already been charged."""
        return order_id in self._charged

    def charged_amount(self, order_id: str) -> float:
        """Total charged for ``order_id`` (0.0 if never charged)."""
        return self._charged.get(order_id, 0.0)

    def _lock_for(self, order_id: str) -> asyncio.Lock:
        lock = self._order_locks.get(order_id)
        if lock is None:
            lock = self._order_locks[order_id] = asyncio.Lock()
        return lock

    def _record(self, order_id: str, amount: float) -> None:
        self.total_charged += amount
        self.charges.append({"order_id": order_id, "amount": amount})
        self._charged[order_id] = self._charged.get(order_id, 0.0) + amount
