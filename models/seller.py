from datetime import datetime
from database.db import db


class Seller(db.Model):
    __tablename__ = "sellers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    seller_code = db.Column(db.String(20), unique=True, nullable=False)

    seller_name = db.Column(db.String(120), nullable=False)
    shop_name = db.Column(db.String(150), nullable=False)
    shop_description = db.Column(db.Text)
    contact_number = db.Column(db.String(20), nullable=False)
    pickup_address = db.Column(db.Text, nullable=False)
    pickup_pin_code = db.Column(db.String(10), nullable=False)
    business_category = db.Column(db.String(80))

    # Payout / Direct Receiving UPI & Bank Details
    bank_account_name = db.Column(db.String(120))
    bank_account_number = db.Column(db.String(50))
    ifsc_code = db.Column(db.String(20))
    upi_id = db.Column(db.String(100), nullable=False)
    document_path = db.Column(db.String(255))

    approval_status = db.Column(db.String(30), default="pending")  # pending | approved | rejected | suspended
    custom_commission_rate = db.Column(db.Float, nullable=True)

    # Financial Ledger (Direct-to-Seller Model)
    escrow_balance = db.Column(db.Float, default=0.0)
    withdrawable_balance = db.Column(db.Float, default=0.0)
    commission_due_balance = db.Column(db.Float, default=0.0)  # Commission + Delivery fee Seller owes Admin/Rider
    total_earned = db.Column(db.Float, default=0.0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship("Product", backref="seller", lazy=True, cascade="all, delete-orphan")
    orders = db.relationship("Order", backref="seller", lazy=True)

    def __repr__(self):
        return f"<Seller {self.seller_code} - {self.shop_name}>"
