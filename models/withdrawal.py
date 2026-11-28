from datetime import datetime
from database.db import db


class Withdrawal(db.Model):
    __tablename__ = "withdrawals"

    id = db.Column(db.Integer, primary_key=True)
    withdrawal_uid = db.Column(db.String(30), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    role_type = db.Column(db.String(20), nullable=False)  # seller | delivery
    amount = db.Column(db.Float, nullable=False)
    payout_details = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(25), default="pending")  # pending | approved | paid | rejected
    admin_note = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", lazy=True)

    def __repr__(self):
        return f"<Withdrawal {self.withdrawal_uid} ₹{self.amount} ({self.status})>"
