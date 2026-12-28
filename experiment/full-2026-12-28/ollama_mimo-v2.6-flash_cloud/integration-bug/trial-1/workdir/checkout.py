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
    # Reserve stock first (atomic check-and-decrement) so a charge can never
    # happen for stock that is no longer available.
    reserved = await inventory.decrement(quantity)
    if not reserved:
        print(f"Order {order_id}: out of stock")
        return False

    charged = await gateway.charge(order_id, quantity * price)
    if not charged:
        # Payment failed: release the reservation so the stock is not lost.
        await inventory.increment(quantity)
        print(f"Order {order_id}: payment failed — reservation released")
        return False

    print(f"Order {order_id}: SUCCESS")
    return True
