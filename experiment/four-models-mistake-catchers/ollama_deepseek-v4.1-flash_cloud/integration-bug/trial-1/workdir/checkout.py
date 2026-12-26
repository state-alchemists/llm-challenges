import asyncio
from inventory import Inventory
from payments import ChargeOutcome, PaymentGateway


async def checkout(
    order_id: str,
    quantity: int,
    price: float,
    inventory: Inventory,
    gateway: PaymentGateway,
) -> bool:
    """Place one order: take the stock first, then charge for it.

    The order of the two side effects is the whole fix:

    1. ``inventory.reserve`` runs *before* the charge and is atomic, so
       concurrent checkouts can never take the same unit twice and stock can
       never go negative.
    2. Because the reservation *is* the delivery, there is no step left after
       a successful charge that could fail — so a charge always has its item
       (no ghost charges).
    3. If the charge fails, the reservation is released, so an unpaid order
       holds no stock.
    4. The charge goes through ``gateway.charge_once``, which is idempotent
       per order id: retries and concurrent duplicates cannot charge twice.
       The whole body runs under ``gateway.order_guard`` so duplicate attempts
       for one order queue up instead of reserving stock and then discarding it.
    """
    if quantity <= 0 or price < 0:
        print(f"Order {order_id}: invalid quantity or price")
        return False

    async with gateway.order_guard(order_id):
        # This order already went through, here or on a retried request:
        # report the original result without touching stock or money again.
        if await gateway.is_charged(order_id):
            print(f"Order {order_id}: already paid — duplicate request ignored")
            return True

        if not await inventory.reserve(quantity):
            print(f"Order {order_id}: out of stock")
            return False

        outcome = await gateway.charge_once(order_id, quantity * price)

        if outcome is ChargeOutcome.CHARGED:
            print(f"Order {order_id}: SUCCESS")
            return True

        # No money moved: give the reserved units back.
        await inventory.increment(quantity)

        if outcome is ChargeOutcome.ALREADY_CHARGED:
            # Paid and delivered by a request that bypassed the guard; ours
            # must not deliver a second item.
            print(f"Order {order_id}: paid by a concurrent request — duplicate delivery prevented")
            return True

        print(f"Order {order_id}: payment failed")
        return False
