from flask import current_app
from database.db import db
from models.commission import Commission
from models.seller import Seller


class CommissionService:
    @staticmethod
    def get_rate_for_seller(seller: Seller) -> float:
        if seller and seller.custom_commission_rate is not None:
            return float(seller.custom_commission_rate)
        return float(current_app.config.get("DEFAULT_COMMISSION_PERCENT", 10.0))

    @staticmethod
    def calculate_split(gross_amount: float, seller: Seller) -> tuple[float, float, float]:
        """Returns (commission_rate, commission_amount, seller_net_amount)."""
        rate = CommissionService.get_rate_for_seller(seller)
        commission_amt = round((gross_amount * rate) / 100.0, 2)
        seller_net = round(max(0.0, gross_amount - commission_amt), 2)
        return rate, commission_amt, seller_net

    @staticmethod
    def record_commission(order, rate: float, commission_amt: float) -> Commission:
        gateway_fee = round(order.total_payable * 0.02, 2) if order.payment_method != "COD" else 0.0
        tax_amt = round(commission_amt * 0.18, 2)
        comm = Commission(
            order_id=order.id,
            seller_id=order.seller_id,
            gross_amount=order.subtotal_amount,
            commission_rate=rate,
            commission_earned=commission_amt,
            gateway_fee=gateway_fee,
            tax_amount=tax_amt,
        )
        db.session.add(comm)
        return comm
