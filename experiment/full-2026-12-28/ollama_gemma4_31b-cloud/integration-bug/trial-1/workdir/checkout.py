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
    # Secure the item first to prevent ghost charges
    if not await inventory.decrement(quantity):
        print(f"Order {order_id}: out of stock")
        return False

    # Attempt to charge the customer
    charged = await gateway.charge(order_id, quantity * price)
    if not charged:
        print(f"Order {order_id}: payment failed")
        # Item was secured but payment failed, return item to stock
        await inventory.increment(quantity)
        return False

    print(f"Order {order_id}: SUCCESS")
    return True
