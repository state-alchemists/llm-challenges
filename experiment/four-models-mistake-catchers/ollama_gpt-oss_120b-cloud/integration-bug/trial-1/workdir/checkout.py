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
    """Process an order ensuring atomic stock reservation and safe payment.

    Steps:
    1. Attempt to decrement (reserve) the requested quantity.
    2. If reservation fails, the item is out of stock.
    3. Charge the payment.
    4. If payment fails, restore the reserved stock.
    5. Return success only if both reservation and charge succeed.
    """
    # Reserve stock before charging to avoid ghost charges.
    decremented = await inventory.decrement(quantity)
    if not decremented:
        print(f"Order {order_id}: out of stock")
        return False

    charged = await gateway.charge(order_id, quantity * price)
    if not charged:
        # Refund the stock reservation on payment failure.
        await inventory.increment(quantity)
        print(f"Order {order_id}: payment failed")
        return False

    print(f"Order {order_id}: SUCCESS")
    return True
