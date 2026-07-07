from datetime import date
from uuid import uuid4

from app.models import EcommerceOrder, EcommerceOrderItem


def build_invoice_number(prefix="VB-ACC"):
    return f"{prefix}-{date.today().strftime('%Y%m%d')}-{uuid4().hex[:8].upper()}"


def cart_totals(cart_items, coupon=None):
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    discount = 0
    if coupon and coupon.active:
        discount = round(subtotal * coupon.discount_percent / 100)
    return {"subtotal": subtotal, "discount": discount, "total": max(0, subtotal - discount)}


def create_order_from_cart(user, cart_items, totals):
    order = EcommerceOrder(
        user=user,
        invoice_number=build_invoice_number(),
        subtotal=totals["subtotal"],
        discount=totals["discount"],
        total=totals["total"],
    )
    for item in cart_items:
        order.items.append(
            EcommerceOrderItem(product=item.product, quantity=item.quantity, unit_price=item.product.price)
        )
    return order
