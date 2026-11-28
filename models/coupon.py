from datetime import datetime
from database.db import db


class Coupon(db.Model):
    __tablename__ = "coupons"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(30), unique=True, nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("sellers.id"), nullable=True)  # None = Platform-wide coupon
    discount_type = db.Column(db.String(20), default="flat")  # flat | percent
    discount_value = db.Column(db.Float, nullable=False)
    min_order_amount = db.Column(db.Float, default=0.0)
    max_discount = db.Column(db.Float, default=500.0)
    is_active = db.Column(db.Boolean, default=True)
    expires_at = db.Column(db.DateTime, nullable=True)

    def calculate_discount(self, subtotal: float) -> float:
        if not self.is_active or subtotal < self.min_order_amount:
            return 0.0
        if self.expires_at and self.expires_at < datetime.utcnow():
            return 0.0
        if self.discount_type == "flat":
            return min(self.discount_value, subtotal)
        raw_discount = (subtotal * self.discount_value) / 100.0
        return round(min(raw_discount, self.max_discount, subtotal), 2)

    def __repr__(self):
        return f"<Coupon {self.code}>"
