from datetime import datetime
from database.db import db


class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    payment_uid = db.Column(db.String(35), unique=True, nullable=False)
    checkout_group_id = db.Column(db.String(30), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(30), nullable=False)  # UPI | Card | NetBanking | Wallet | COD
    gateway_ref = db.Column(db.String(100))
    status = db.Column(db.String(30), default="success")  # pending | success | failed | refunded
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", lazy=True)

    def __repr__(self):
        return f"<Payment {self.payment_uid} ₹{self.amount} ({self.status})>"
