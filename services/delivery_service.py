from datetime import datetime
from database.db import db
from models.delivery import Delivery
from models.delivery_partner import DeliveryPartner
from models.order import Order
from models.seller import Seller
from models.transaction import Transaction
from models.notification import Notification
from utils.helpers import generate_uid


class DeliveryService:
    @staticmethod
    def get_available_jobs(partner: DeliveryPartner) -> list:
        """Return orders marked 'Ready for Pickup' that match the partner's serviceable PINs and aren't their own."""
        if not partner or not partner.is_online or partner.approval_status != "approved":
            return []
        open_deliveries = (
            Delivery.query.join(Order)
            .filter(
                Order.order_status == "Ready for Pickup",
                Delivery.delivery_partner_id.is_(None),
            )
            .all()
        )
        return [
            d
            for d in open_deliveries
            if partner.serves_pin(d.drop_pin_code)
            and d.order.customer_id != partner.user_id
            and d.order.seller.user_id != partner.user_id
        ]

    @staticmethod
    def accept_job(delivery_id: int, partner: DeliveryPartner) -> tuple[bool, str]:
        if not partner or not partner.is_online:
            return False, "You must switch your status to ONLINE before accepting jobs."
        delivery = Delivery.query.get(delivery_id)
        if not delivery or delivery.delivery_partner_id is not None:
            return False, "This delivery job is no longer available."
        if delivery.order.customer_id == partner.user_id or delivery.order.seller.user_id == partner.user_id:
            return False, "Conflict of interest: You cannot deliver your own order."

        delivery.delivery_partner_id = partner.id
        delivery.status = "assigned"
        delivery.order.order_status = "Delivery Partner Assigned"

        db.session.add(
            Notification(
                user_id=delivery.order.customer_id,
                title="Delivery Partner Assigned",
                message=f"{partner.user.full_name} ({partner.vehicle_type}) will deliver order {delivery.order.order_number}.",
                link_url=f"/orders/track/{delivery.order.id}",
            )
        )
        db.session.add(
            Notification(
                user_id=delivery.order.seller.user_id,
                title="Rider Assigned for Pickup",
                message=f"Rider {partner.user.full_name} is on the way to pick up {delivery.order.order_number}.",
                link_url="/seller/orders",
            )
        )
        db.session.commit()
        return True, f"Delivery job for {delivery.order.order_number} assigned to you!"

    @staticmethod
    def auto_assign_partner(delivery: Delivery) -> tuple[bool, str]:
        """Automatically assign an eligible online partner serving the drop PIN."""
        eligible = DeliveryPartner.query.filter_by(approval_status="approved", is_online=True).all()
        for partner in eligible:
            if (
                partner.serves_pin(delivery.drop_pin_code)
                and delivery.order.customer_id != partner.user_id
                and delivery.order.seller.user_id != partner.user_id
            ):
                delivery.assignment_mode = "auto"
                return DeliveryService.accept_job(delivery.id, partner)
        return False, "No eligible online delivery partner currently covers that PIN code."

    @staticmethod
    def update_transit_stage(delivery_id: int, partner_id: int, stage: str) -> tuple[bool, str]:
        delivery = Delivery.query.filter_by(id=delivery_id, delivery_partner_id=partner_id).first()
        if not delivery:
            return False, "Delivery record not found."

        if stage == "picked_up" and delivery.status == "assigned":
            delivery.status = "picked_up"
            delivery.picked_up_at = datetime.utcnow()
            delivery.order.order_status = "Picked Up"
        elif stage == "out_for_delivery" and delivery.status == "picked_up":
            delivery.status = "out_for_delivery"
            delivery.order.order_status = "Out for Delivery"
        else:
            return False, "Invalid delivery status transition."

        db.session.add(
            Notification(
                user_id=delivery.order.customer_id,
                title=f"Order {delivery.order.order_number}: {delivery.order.order_status}",
                message=f"Share OTP {delivery.order.delivery_otp} at the doorstep to confirm delivery.",
                link_url=f"/orders/track/{delivery.order.id}",
            )
        )
        db.session.commit()
        return True, f"Status updated to '{delivery.order.order_status}'."

    @staticmethod
    def confirm_delivery_with_otp(delivery_id: int, partner: DeliveryPartner, entered_otp: str) -> tuple[bool, str]:
        delivery = Delivery.query.filter_by(id=delivery_id, delivery_partner_id=partner.id).first()
        if not delivery:
            return False, "Delivery record not found."
        if str(entered_otp).strip() != str(delivery.order.delivery_otp).strip():
            return False, "Incorrect Delivery OTP. Ask the customer for their 4-digit OTP."

        order = delivery.order
        delivery.status = "delivered"
        delivery.delivered_at = datetime.utcnow()
        order.order_status = "Delivered"
        if order.payment_method == "COD":
            order.payment_status = "paid"

        # 1. Record Seller Direct Revenue & Dues Owed to Admin + Delivery Partner
        seller = Seller.query.get(order.seller_id)
        if seller:
            total_dues = round(order.commission_amount + delivery.delivery_fee, 2)
            seller.commission_due_balance = round(seller.commission_due_balance + total_dues, 2)
            seller.total_earned = round(seller.total_earned + order.seller_net_amount, 2)
            db.session.add(
                Transaction(
                    txn_uid=generate_uid("TXN"),
                    user_id=seller.user_id,
                    role_context="seller",
                    txn_type="debit",
                    amount=total_dues,
                    description=f"Admin Fee (₹{order.commission_amount}) + Rider Fee (₹{delivery.delivery_fee}) due for {order.order_number}",
                    reference_id=order.order_number,
                )
            )

        # 2. Credit Delivery Partner Earnings
        partner.withdrawable_balance = round(partner.withdrawable_balance + delivery.delivery_fee, 2)
        partner.total_earned = round(partner.total_earned + delivery.delivery_fee, 2)
        partner.completed_deliveries += 1
        db.session.add(
            Transaction(
                txn_uid=generate_uid("TXN"),
                user_id=partner.user_id,
                role_context="delivery",
                txn_type="credit",
                amount=delivery.delivery_fee,
                description=f"Delivery payout for order {order.order_number}",
                reference_id=order.order_number,
            )
        )

        db.session.add(
            Notification(
                user_id=order.customer_id,
                title="Order Delivered!",
                message=f"Order {order.order_number} has been delivered. Rate your experience!",
                link_url=f"/orders/{order.id}",
            )
        )
        db.session.commit()
        return True, "Delivery confirmed! Payouts and Seller dues recorded."
