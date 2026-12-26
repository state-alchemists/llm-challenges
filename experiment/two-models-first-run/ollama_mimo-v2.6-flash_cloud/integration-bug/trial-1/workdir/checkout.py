from inventory import Inventory
from payments import PaymentGateway


async def checkout(
    order_id: str,
    quantity: int,
    price: float,
    inventory: Inventory,
    gateway: PaymentGateway,
) -> bool:
    if quantity <= 0:
        print(f"Order {order_id}: invalid quantity")
        return False

    # Take the order before touching stock: concurrent duplicates for the same
    # order_id lose here instead of each reserving their own unit.
    if not gateway.claim(order_id):
        reason = "already charged" if gateway.was_charged(order_id) else "already in progress"
        print(f"Order {order_id}: {reason} — duplicate rejected")
        return False

    # Reserve BEFORE paying. The unit is committed first, so money only moves
    # once the item is guaranteed to exist and be deliverable.
    reserved = await inventory.reserve(quantity)
    if not reserved:
        gateway.release_claim(order_id)
        print(f"Order {order_id}: out of stock")
        return False

    charged = await gateway.charge(order_id, quantity * price)
    if not charged:
        # Nothing was sold: hand the reserved unit back and let the order retry.
        await inventory.increment(quantity)
        gateway.release_claim(order_id)
        print(f"Order {order_id}: payment failed")
        return False

    # The charge settles the order, so the in-flight claim is no longer needed;
    # the charge ledger itself now rejects any further attempt for this order.
    # The reservation is never released — it is the delivery, which is why each
    # successful charge is backed by exactly one delivered item.
    gateway.release_claim(order_id)
    print(f"Order {order_id}: SUCCESS")
    return True
