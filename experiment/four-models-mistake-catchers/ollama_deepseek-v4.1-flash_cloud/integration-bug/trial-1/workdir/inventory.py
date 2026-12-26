import asyncio


class Inventory:
    """Stock ledger.

    Every read and every mutation happens while holding ``_lock``, and the
    check-and-take inside a reservation has no ``await`` in it, so a
    reservation either takes the full quantity or takes nothing. That is what
    keeps ``_stock`` from ever going negative, no matter how many checkouts
    run concurrently.
    """

    def __init__(self, stock: int):
        self._stock = stock
        self._lock = asyncio.Lock()

    async def check_stock(self, quantity: int) -> bool:
        """Read-only probe. Never use this as a gate before taking stock."""
        await asyncio.sleep(0.02)
        async with self._lock:
            return self._stock >= quantity

    async def reserve(self, quantity: int) -> bool:
        """Atomically take ``quantity`` units, or take nothing.

        Unlike a check followed by a later decrement, this cannot be
        interleaved with another checkout: the comparison and the subtraction
        happen with no ``await`` between them. Returns ``True`` if the units
        are now yours.
        """
        if quantity <= 0:
            return False
        await asyncio.sleep(0.02)
        async with self._lock:
            return self._take(quantity)

    async def decrement(self, quantity: int) -> bool:
        """Backwards-compatible alias for :meth:`reserve`."""
        return await self.reserve(quantity)

    async def increment(self, quantity: int) -> None:
        """Return units to stock (restock, or releasing a reservation)."""
        if quantity <= 0:
            return
        await asyncio.sleep(0.01)
        async with self._lock:
            self._stock += quantity

    def _take(self, quantity: int) -> bool:
        # Called with the lock held; no awaits inside, so this is atomic.
        if self._stock >= quantity:
            self._stock -= quantity
            return True
        return False

    @property
    def stock(self) -> int:
        return self._stock
