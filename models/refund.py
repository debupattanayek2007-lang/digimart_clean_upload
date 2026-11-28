from datetime import datetime
from database.db import db


class Refund(db.Model):
    __tablename__ = "refunds"

    id = db.Column(db.Integer, primary_key=True)
    refund_uid = db.Column(db.String(30), unique=True, nullable=False)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    refund_to = db.Column(db.String(30), default="wallet")  # wallet | original_source
    status = db.Column(db.String(25), default="processed")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    order = db.relationship("Order", lazy=True)
    user = db.relationship("User", lazy=True)

    def __repr__(self):
        return f"<Refund {self.refund_uid} ₹{self.amount}>"
