from database.db import db
from models.payment import Payment
from models.wallet import Wallet
from models.transaction import Transaction
from integrations.payment_gateway import PaymentGateway
from utils.helpers import generate_uid


class PaymentService:
    @staticmethod
    def process_checkout_payment(
        user_id: int,
        checkout_group_id: str,
        amount: float,
        method: str,
        rzp_order_id: str = "",
        rzp_payment_id: str = "",
        rzp_signature: str = "",
    ) -> tuple[bool, str, Payment | None]:
        if method == "Wallet":
            wallet = Wallet.query.filter_by(user_id=user_id).first()
            if not wallet or wallet.balance < amount:
                return False, "Insufficient wallet balance.", None
            wallet.balance = round(wallet.balance - amount, 2)
            db.session.add(
                Transaction(
                    txn_uid=generate_uid("TXN"),
                    user_id=user_id,
                    role_context="customer",
                    txn_type="debit",
                    amount=amount,
                    description=f"Checkout payment for group {checkout_group_id}",
                    reference_id=checkout_group_id,
                )
            )
            gateway_ref = f"WALLET-{checkout_group_id}"
            status = "success"
        elif method == "COD":
            gateway_ref = f"COD-{checkout_group_id}"
            status = "pending"
        else:
            # Real UPI / Card / NetBanking verification via Razorpay
            order_ref = rzp_order_id or PaymentGateway.create_payment_order(amount, receipt=checkout_group_id)["gateway_order_id"]
            verification = PaymentGateway.verify_payment(
                order_ref, method, rzp_payment_id, rzp_signature
            )
            if not verification["verified"]:
                return False, "Payment signature verification failed. No money was charged.", None
            gateway_ref = verification["gateway_ref"]
            status = "success"

        payment = Payment(
            payment_uid=generate_uid("PAY"),
            checkout_group_id=checkout_group_id,
            user_id=user_id,
            amount=amount,
            method=method,
            gateway_ref=gateway_ref,
            status=status,
        )
        db.session.add(payment)
        db.session.flush()
        return True, f"Payment verified ({payment.payment_uid}).", payment
