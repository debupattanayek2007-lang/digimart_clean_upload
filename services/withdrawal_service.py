from datetime import datetime
from database.db import db
from models.user import User
from models.withdrawal import Withdrawal
from models.transaction import Transaction
from utils.helpers import generate_uid


class WithdrawalService:
    @staticmethod
    def request_withdrawal(user: User, role_type: str, amount: float) -> tuple[bool, str]:
        amt = round(float(amount or 0), 2)
        if amt < 100:
            return False, "Minimum withdrawal amount is ₹100.00."

        if role_type == "seller":
            profile = user.seller_profile
            if not profile or profile.withdrawable_balance < amt:
                return False, "Insufficient withdrawable seller balance."
            profile.withdrawable_balance = round(profile.withdrawable_balance - amt, 2)
            payout_info = profile.upi_id or f"{profile.bank_account_number} ({profile.ifsc_code})"
        elif role_type == "delivery":
            profile = user.delivery_profile
            if not profile or profile.withdrawable_balance < amt:
                return False, "Insufficient withdrawable delivery balance."
            profile.withdrawable_balance = round(profile.withdrawable_balance - amt, 2)
            payout_info = profile.upi_id or profile.bank_details
        else:
            return False, "Invalid role type for withdrawal."

        wd = Withdrawal(
            withdrawal_uid=generate_uid("WDR"),
            user_id=user.id,
            role_type=role_type,
            amount=amt,
            payout_details=payout_info or "Registered Bank/UPI",
            status="pending",
        )
        db.session.add(wd)
        db.session.add(
            Transaction(
                txn_uid=generate_uid("TXN"),
                user_id=user.id,
                role_context=role_type,
                txn_type="debit",
                amount=amt,
                description=f"Withdrawal request {wd.withdrawal_uid}",
                reference_id=wd.withdrawal_uid,
            )
        )
        db.session.commit()
        return True, f"Withdrawal request {wd.withdrawal_uid} for ₹{amt:.2f} submitted."

    @staticmethod
    def process_withdrawal(withdrawal_id: int, action: str, note: str = "") -> tuple[bool, str]:
        wd = Withdrawal.query.get(withdrawal_id)
        if not wd or wd.status != "pending":
            return False, "Pending withdrawal request not found."

        if action == "approve":
            wd.status = "paid"
            wd.admin_note = note or "Settled via bank/UPI transfer"
            wd.processed_at = datetime.utcnow()
            db.session.commit()
            return True, f"Withdrawal {wd.withdrawal_uid} marked as PAID."

        if action == "reject":
            wd.status = "rejected"
            wd.admin_note = note or "Rejected by Admin"
            wd.processed_at = datetime.utcnow()
            user = User.query.get(wd.user_id)
            if wd.role_type == "seller" and user.seller_profile:
                user.seller_profile.withdrawable_balance = round(user.seller_profile.withdrawable_balance + wd.amount, 2)
            elif wd.role_type == "delivery" and user.delivery_profile:
                user.delivery_profile.withdrawable_balance = round(user.delivery_profile.withdrawable_balance + wd.amount, 2)
            db.session.commit()
            return True, f"Withdrawal {wd.withdrawal_uid} rejected and funds restored."

        return False, "Invalid action."
