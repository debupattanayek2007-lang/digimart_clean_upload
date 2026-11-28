from collections import defaultdict
from flask import current_app
from database.db import db
from models.address import Address
from models.cart import CartItem
from models.order import Order
from models.order_item import OrderItem
from models.delivery import Delivery
from models.seller import Seller
from models.notification import Notification
from services.cart_service import CartService
from services.inventory_service import InventoryService
from services.commission_service import CommissionService
from utils.helpers import generate_uid, generate_otp


class OrderService:
    @staticmethod
    def place_order_from_cart(
        user,
        address_id: int,
        payment_method: str,
        coupon_code: str = None,
        utr_number: str = "",
    ) -> tuple[bool, str, str | None]:
        address = Address.query.filter_by(id=address_id, user_id=user.id).first()
        if not address:
            return False, "Please select a valid delivery address.", None

        if payment_method == "Direct_UPI" and len((utr_number or "").strip()) < 8:
            return False, "Please enter a valid 12-digit UPI / PhonePe Transaction UTR number after paying the Seller.", None

        base_del_fee = float(current_app.config.get("DEFAULT_DELIVERY_CHARGE", 40.0))
        summary = CartService.get_cart_summary(user.id, coupon_code, base_del_fee)
        items = summary["items"]
        if not items:
            return False, "Your shopping cart is empty.", None

        # Verify stock, PIN serviceability, and prevent fake self-orders
        for item in items:
            if user.seller_profile and item.product.seller_id == user.seller_profile.id:
                return False, f"You cannot purchase your own product ('{item.product.name}').", None
            if not item.product.is_deliverable_to(address.pin_code):
                return False, f"'{item.product.name}' cannot be delivered to PIN {address.pin_code}.", None
            if not InventoryService.has_stock(item.product_id, item.quantity):
                return False, f"Insufficient stock for '{item.product.name}'.", None

        checkout_group_id = generate_uid("CHK")
        grouped = defaultdict(list)
        for item in items:
            grouped[item.product.seller_id].append(item)

        seller_count = len(grouped)
        per_order_discount = round(summary["discount"] / seller_count, 2) if seller_count else 0.0

        for seller_id, seller_items in grouped.items():
            seller = Seller.query.get(seller_id)
            sub_subtotal = round(sum(i.line_total for i in seller_items), 2)
            net_after_disc = round(max(0.0, sub_subtotal - per_order_discount), 2)
            rate, comm_amt, seller_net = CommissionService.calculate_split(net_after_disc, seller)
            order_total = round(net_after_disc + base_del_fee, 2)

            pay_status = "cod_doorstep" if payment_method == "COD" else f"upi_utr:{utr_number.strip()}"

            order = Order(
                order_number=generate_uid("ORD"),
                checkout_group_id=checkout_group_id,
                customer_id=user.id,
                seller_id=seller_id,
                shipping_name=address.recipient_name,
                shipping_mobile=address.mobile,
                shipping_address=address.formatted,
                shipping_pin_code=address.pin_code,
                subtotal_amount=sub_subtotal,
                discount_amount=per_order_discount,
                delivery_charge=base_del_fee,
                commission_amount=comm_amt,
                seller_net_amount=seller_net,
                total_payable=order_total,
                payment_method=payment_method,
                payment_status=pay_status,
                order_status="Seller Notified",
                delivery_otp=generate_otp(4),
            )
            db.session.add(order)
            db.session.flush()

            for ci in seller_items:
                InventoryService.deduct_stock(ci.product_id, ci.quantity)
                db.session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=ci.product_id,
                        product_name=ci.product.name,
                        unit_price=ci.product.selling_price,
                        quantity=ci.quantity,
                        line_total=ci.line_total,
                    )
                )

            CommissionService.record_commission(order, rate, comm_amt)

            db.session.add(
                Delivery(
                    order_id=order.id,
                    pickup_address=f"{seller.pickup_address} ({seller.pickup_pin_code})",
                    drop_address=address.formatted,
                    drop_pin_code=address.pin_code,
                    delivery_fee=base_del_fee,
                    status="awaiting_pickup",
                )
            )

            pay_note = "Cash on Delivery" if payment_method == "COD" else f"Direct UPI Paid (UTR: {utr_number.strip()})"
            db.session.add(
                Notification(
                    user_id=seller.user_id,
                    title=f"New Order {order.order_number} ({pay_note})",
                    message=f"Total: ₹{order.total_payable}. Chat with customer or accept order to pack.",
                    link_url="/seller/orders",
                )
            )

        CartItem.query.filter_by(user_id=user.id).delete()
        db.session.commit()
        return True, "Order placed! You can chat directly with the Seller on your order page.", checkout_group_id

    @staticmethod
    def update_seller_order_stage(order_id: int, seller_id: int, next_status: str) -> tuple[bool, str]:
        order = Order.query.filter_by(id=order_id, seller_id=seller_id).first()
        if not order:
            return False, "Order not found."

        allowed_transitions = {
            "Order Placed": ["Order Accepted", "Cancelled"],
            "Seller Notified": ["Order Accepted", "Cancelled"],
            "Order Accepted": ["Preparing Order", "Cancelled"],
            "Preparing Order": ["Ready for Pickup"],
        }
        if next_status not in allowed_transitions.get(order.order_status, []):
            return False, f"Cannot transition order from '{order.order_status}' to '{next_status}'."

        if next_status == "Cancelled":
            return OrderService.cancel_order(order, "Rejected by Seller")

        order.order_status = next_status
        db.session.add(
            Notification(
                user_id=order.customer_id,
                title=f"Order {order.order_number} Updated",
                message=f"Your order status is now: {next_status}.",
                link_url=f"/orders/{order.id}",
            )
        )
        db.session.commit()
        return True, f"Order marked as '{next_status}'."

    @staticmethod
    def cancel_order(order: Order, reason: str) -> tuple[bool, str]:
        if not order.is_cancellable:
            return False, "This order can no longer be cancelled."

        order.order_status = "Cancelled"
        order.cancellation_reason = reason

        for item in order.items:
            InventoryService.restore_stock(item.product_id, item.quantity)

        db.session.commit()
        return True, f"Order {order.order_number} has been cancelled."
