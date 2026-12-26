import asyncio
from typing import Dict

from inventory import Inventory
from payments import PaymentGateway


# An order may be attempted only once. Every order_id maps to the single
# future holding its outcome, so a duplicate or concurrent checkout of the
# same order joins the original attempt instead of charging or shipping again.
_order_lock = asyncio.Lock()
_order_outcomes: Dict[str, "asyncio.Future[bool]"] = {}


async def _claim_order(order_id: str):
    """Return (future holding the outcome, whether this call owns the attempt)."""
    async with _order_lock:
        future = _order_outcomes.get(order_id)
        if future is not None:
            return future, False
        future = asyncio.get_running_loop().create_future()
        _order_outcomes[order_id] = future
        return future, True


async def _release_reservation(order_id: str, quantity: int, inventory: Inventory) -> None:
    try:
        await inventory.release(quantity)
    except Exception as exc:  # never mask the original failure
        print(f"Order {order_id}: ALERT could not release {quantity} unit(s): {exc!r}")


async def _process(
    order_id: str,
    quantity: int,
    price: float,
    inventory: Inventory,
    gateway: PaymentGateway,
) -> bool:
    # Take the stock *before* the money. The reservation is the delivery:
    # once it is held, no later step can fail and leave a paying customer
    # without an item.
    reserved = await inventory.reserve(quantity)
    if not reserved:
        print(f"Order {order_id}: out of stock")
        return False

    try:
        charged = await gateway.charge(order_id, quantity * price)
    except BaseException:
        # Payment raised (timeout, cancellation, gateway error): the customer
        # did not get an item, so the stock must go back.
        await _release_reservation(order_id, quantity, inventory)
        raise

    if not charged:
        await _release_reservation(order_id, quantity, inventory)
        print(f"Order {order_id}: payment failed, reservation released")
        return False

    print(f"Order {order_id}: SUCCESS")
    return True


async def checkout(
    order_id: str,
    quantity: int,
    price: float,
    inventory: Inventory,
    gateway: PaymentGateway,
) -> bool:
    if quantity <= 0:
        print(f"Order {order_id}: invalid quantity {quantity}")
        return False
    if price < 0:
        print(f"Order {order_id}: invalid price {price}")
        return False

    outcome, owns_attempt = await _claim_order(order_id)
    if not owns_attempt:
        return await asyncio.shield(outcome)

    try:
        result = await _process(order_id, quantity, price, inventory, gateway)
    except BaseException:
        if not outcome.done():
            outcome.set_result(False)
        raise

    outcome.set_result(result)
    return result
