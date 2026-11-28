from database.db import db
from models.cart import CartItem
from models.product import Product
from models.coupon import Coupon


class CartService:
    @staticmethod
    def add_to_cart(user_id: int, product_id: int, qty: int = 1) -> tuple[bool, str]:
        product = Product.query.get(product_id)
        if not product or not product.is_active:
            return False, "Product is unavailable."
        if product.stock_available < qty:
            return False, "Requested quantity exceeds available stock."

        existing = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()
        if existing:
            new_qty = existing.quantity + qty
            if new_qty > product.stock_available:
                return False, f"Only {product.stock_available} units available in stock."
            existing.quantity = new_qty
        else:
            db.session.add(CartItem(user_id=user_id, product_id=product_id, quantity=qty))

        db.session.commit()
        return True, f"Added '{product.name}' to your cart."

    @staticmethod
    def update_quantity(user_id: int, item_id: int, qty: int) -> tuple[bool, str]:
        item = CartItem.query.filter_by(id=item_id, user_id=user_id).first()
        if not item:
            return False, "Cart item not found."
        if qty <= 0:
            db.session.delete(item)
            db.session.commit()
            return True, "Item removed from cart."
        if qty > item.product.stock_available:
            return False, f"Only {item.product.stock_available} units left in stock."
        item.quantity = qty
        db.session.commit()
        return True, "Cart updated."

    @staticmethod
    def get_cart_summary(user_id: int, coupon_code: str = None, base_delivery_fee: float = 40.0) -> dict:
        items = CartItem.query.filter_by(user_id=user_id).all()
        subtotal = round(sum(item.line_total for item in items), 2)
        seller_ids = {item.product.seller_id for item in items if item.product}
        # Delivery charge applies per seller shipment
        delivery_total = round(base_delivery_fee * len(seller_ids), 2) if items else 0.0

        discount = 0.0
        applied_coupon = None
        if coupon_code and subtotal > 0:
            coupon = Coupon.query.filter_by(code=coupon_code.strip().upper(), is_active=True).first()
            if coupon:
                discount = coupon.calculate_discount(subtotal)
                applied_coupon = coupon.code

        grand_total = round(max(0.0, subtotal + delivery_total - discount), 2)
        return {
            "items": items,
            "seller_count": len(seller_ids),
            "subtotal": subtotal,
            "delivery_total": delivery_total,
            "discount": discount,
            "applied_coupon": applied_coupon,
            "grand_total": grand_total,
        }
