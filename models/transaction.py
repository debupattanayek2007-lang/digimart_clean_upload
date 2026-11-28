from datetime import datetime
from database.db import db


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    txn_uid = db.Column(db.String(35), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    role_context = db.Column(db.String(30), nullable=False)  # customer | seller | delivery | admin
    txn_type = db.Column(db.String(20), nullable=False)      # credit | debit
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    reference_id = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", lazy=True)

    def __repr__(self):
        return f"<Transaction {self.txn_uid} {self.txn_type} ₹{self.amount}>"
