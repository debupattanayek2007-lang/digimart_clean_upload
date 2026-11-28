from database.db import db
from models.order import Order
from models.refund import Refund
from models.return_request import ReturnRequest
from services.wallet_service import WalletService
from utils.helpers import generate_uid


class RefundService:
    @staticmethod
    def issue_instant_refund(order: Order) -> Refund:
        refund_amt = order.total_payable
        order.payment_status = "refunded"
        WalletService.credit_wallet(
            order.customer_id,
            refund_amt,
            f"Refund for Order {order.order_number}",
            reference_id=order.order_number,
        )
        refund = Refund(
            refund_uid=generate_uid("RFD"),
            order_id=order.id,
            user_id=order.customer_id,
            amount=refund_amt,
            refund_to="wallet",
            status="processed",
        )
        db.session.add(refund)
        return refund

    @staticmethod
    def create_return_request(order: Order, customer_id: int, reason: str) -> tuple[bool, str]:
        if not order.is_returnable:
            return False, "This order is not eligible for return."
        req = ReturnRequest(
            return_uid=generate_uid("RET"),
            order_id=order.id,
            customer_id=customer_id,
            reason=reason.strip(),
            status="requested",
        )
        db.session.add(req)
        db.session.commit()
        return True, f"Return request {req.return_uid} submitted for review."
