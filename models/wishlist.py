from datetime import datetime
from database.db import db


class Wishlist(db.Model):
    __tablename__ = "wishlists"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship("Product", lazy=True)

    __table_args__ = (db.UniqueConstraint("user_id", "product_id", name="uq_user_wishlist"),)

    def __repr__(self):
        return f"<Wishlist User={self.user_id} Product={self.product_id}>"
