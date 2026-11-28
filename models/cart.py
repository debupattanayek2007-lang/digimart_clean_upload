from datetime import datetime
from database.db import db


class CartItem(db.Model):
    __tablename__ = "cart_items"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship("Product", lazy=True)

    __table_args__ = (db.UniqueConstraint("user_id", "product_id", name="uq_user_product_cart"),)

    @property
    def line_total(self) -> float:
        return round(self.product.selling_price * self.quantity, 2) if self.product else 0.0

    def __repr__(self):
        return f"<CartItem User={self.user_id} Product={self.product_id} Qty={self.quantity}>"
