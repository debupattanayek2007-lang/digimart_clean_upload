from sqlalchemy import func
from database.db import db
from models.user import User
from models.seller import Seller
from models.delivery_partner import DeliveryPartner
from models.order import Order
from models.commission import Commission
from models.refund import Refund
from models.withdrawal import Withdrawal


class ReportService:
    @staticmethod
    def get_admin_kpis() -> dict:
        total_sales = db.session.query(func.coalesce(func.sum(Order.subtotal_amount), 0.0)).filter(
            Order.order_status != "Cancelled"
        ).scalar()
        total_commission = db.session.query(func.coalesce(func.sum(Commission.commission_earned), 0.0)).scalar()
        total_gateway_fees = db.session.query(func.coalesce(func.sum(Commission.gateway_fee), 0.0)).scalar()
        total_taxes = db.session.query(func.coalesce(func.sum(Commission.tax_amount), 0.0)).scalar()
        total_refunds = db.session.query(func.coalesce(func.sum(Refund.amount), 0.0)).scalar()
        total_payouts = db.session.query(func.coalesce(func.sum(Withdrawal.amount), 0.0)).filter(
            Withdrawal.status == "paid"
        ).scalar()

        return {
            "total_sales": round(float(total_sales), 2),
            "total_commission": round(float(total_commission), 2),
            "total_gateway_fees": round(float(total_gateway_fees), 2),
            "total_taxes": round(float(total_taxes), 2),
            "total_refunds": round(float(total_refunds), 2),
            "total_payouts": round(float(total_payouts), 2),
            "total_users": User.query.count(),
            "active_sellers": Seller.query.filter_by(approval_status="approved").count(),
            "active_riders": DeliveryPartner.query.filter_by(approval_status="approved").count(),
            "total_orders": Order.query.count(),
        }
