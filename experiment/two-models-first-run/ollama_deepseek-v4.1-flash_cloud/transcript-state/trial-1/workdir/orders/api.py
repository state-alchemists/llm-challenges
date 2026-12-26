from decimal import Decimal

from orders.models import Order
from orders.pricing import total
from orders.refunds import refund
from orders.text.slug import slugify


def fetch_user(user_id: str) -> dict:
    return {"id": user_id, "name": f"user-{user_id}"}


def order_summary(order: Order, user_id: str) -> dict:
    user = fetch_user(user_id)
    return {"order": order.order_id, "user": user["name"], "total": str(total(order))}


def product_url(title: str) -> str:
    return f"/p/{slugify(title)}"


def issue_refund(order: Order, user_id: str, amount: str) -> dict:
    user = fetch_user(user_id)
    left = refund(order, Decimal(amount))
    return {"order": order.order_id, "by": user["name"], "remaining": str(left)}
