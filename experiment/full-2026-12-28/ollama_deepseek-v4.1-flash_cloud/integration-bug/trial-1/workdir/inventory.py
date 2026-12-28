import asyncio


class Inventory:
    def __init__(self, stock: int):
        self._stock = stock

    async def check_stock(self, quantity: int) -> bool:
        """Advisory only: the answer may be stale by the time you act on it.

        Use `decrement` to actually take stock — it re-checks and takes in one
        step.
        """
        await asyncio.sleep(0.02)
        return self._stock >= quantity

    async def decrement(self, quantity: int) -> bool:
        """Atomically take `quantity` units; False if they are not there.

        The check and the write below have no `await` between them, so no
        other task can run in between: stock can never be taken twice and can
        never go negative. Keep it that way — an `await` inserted between the
        check and the write re-opens the overselling race.
        """
        await asyncio.sleep(0.02)
        if self._stock >= quantity:
            self._stock -= quantity
            return True
        return False

    async def increment(self, quantity: int) -> None:
        await asyncio.sleep(0.01)
        self._stock += quantity

    @property
    def stock(self) -> int:
        return self._stock
