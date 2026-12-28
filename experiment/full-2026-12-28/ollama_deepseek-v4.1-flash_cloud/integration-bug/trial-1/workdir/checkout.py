import asyncio
from inventory import Inventory
from payments import PaymentGateway


async def checkout(
    order_id: str,
    quantity: int,
    price: float,
    inventory: Inventory,
    gateway: PaymentGateway,
) -> bool:
    """Take the stock, then charge for it — in that order, and only once.

    Ordering is what makes the two incidents impossible:

    * Stock is taken first with `Inventory.decrement`, which is an atomic
      check-and-take (no `await` between the check and the write), so two
      concurrent orders can never take the same unit and stock never goes
      negative.
    * Money is only taken for an item that is already out of stock, so a
      successful charge always has its item, with nothing left that can fail
      between the charge and the delivery. A declined charge gives the
      reservation back.
    * `PaymentGateway.charge_once` refuses a second charge for an order that
      already paid, so a retried checkout cannot bill the customer twice.
    """
    if quantity <= 0:
        print(f"Order {order_id}: invalid quantity {quantity}")
        return False

    if not await inventory.decrement(quantity):
        print(f"Order {order_id}: out of stock")
        return False

    try:
        charged = await gateway.charge_once(order_id, quantity * price)
    except Exception:
        await _release(inventory, quantity)
        raise

    if not charged:
        await _release(inventory, quantity)
        print(f"Order {order_id}: payment failed — reservation released")
        return False

    print(f"Order {order_id}: SUCCESS")
    return True


async def _release(inventory: Inventory, quantity: int) -> None:
    """Put a reservation back after a payment that did not go through."""
    await inventory.increment(quantity)
