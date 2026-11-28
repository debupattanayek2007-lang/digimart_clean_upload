from database.db import db
from models.wallet import Wallet
from models.transaction import Transaction
from utils.helpers import generate_uid


class WalletService:
    @staticmethod
    def credit_wallet(user_id: int, amount: float, description: str, reference_id: str = "") -> Wallet:
        wallet = Wallet.query.filter_by(user_id=user_id).first()
        if not wallet:
            wallet = Wallet(user_id=user_id, balance=0.0)
            db.session.add(wallet)
            db.session.flush()

        wallet.balance = round(wallet.balance + float(amount), 2)
        db.session.add(
            Transaction(
                txn_uid=generate_uid("TXN"),
                user_id=user_id,
                role_context="customer",
                txn_type="credit",
                amount=round(float(amount), 2),
                description=description,
                reference_id=reference_id,
            )
        )
        return wallet
