from datetime import datetime
from database.db import db


class Commission(db.Model):
    __tablename__ = "commissions"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), unique=True, nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("sellers.id"), nullable=False)
    gross_amount = db.Column(db.Float, nullable=False)
    commission_rate = db.Column(db.Float, nullable=False)
    commission_earned = db.Column(db.Float, nullable=False)
    gateway_fee = db.Column(db.Float, default=0.0)
    tax_amount = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    order = db.relationship("Order", lazy=True)
    seller = db.relationship("Seller", lazy=True)

    def __repr__(self):
        return f"<Commission Order={self.order_id} Earned=₹{self.commission_earned}>"
