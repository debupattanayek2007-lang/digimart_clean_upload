from datetime import datetime
from database.db import db


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(30), unique=True, nullable=False)
    checkout_group_id = db.Column(db.String(30), nullable=False, index=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("sellers.id"), nullable=False)

    shipping_name = db.Column(db.String(120), nullable=False)
    shipping_mobile = db.Column(db.String(20), nullable=False)
    shipping_address = db.Column(db.Text, nullable=False)
    shipping_pin_code = db.Column(db.String(15), nullable=False)

    subtotal_amount = db.Column(db.Float, nullable=False)
    discount_amount = db.Column(db.Float, default=0.0)
    delivery_charge = db.Column(db.Float, default=0.0)
    commission_amount = db.Column(db.Float, default=0.0)
    seller_net_amount = db.Column(db.Float, nullable=False)
    total_payable = db.Column(db.Float, nullable=False)

    payment_method = db.Column(db.String(30), nullable=False)
    payment_status = db.Column(db.String(30), default="pending")  # pending | paid | refunded
    order_status = db.Column(db.String(40), default="Order Placed")
    delivery_otp = db.Column(db.String(6), nullable=False)
    cancellation_reason = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    items = db.relationship("OrderItem", backref="order", lazy=True, cascade="all, delete-orphan")
    delivery = db.relationship("Delivery", backref="order", uselist=False, cascade="all, delete-orphan")
    return_request = db.relationship("ReturnRequest", backref="order", uselist=False)

    @property
    def is_cancellable(self) -> bool:
        return self.order_status in {
            "Order Placed",
            "Payment Confirmed",
            "Seller Notified",
            "Order Accepted",
            "Preparing Order",
        }

    @property
    def is_returnable(self) -> bool:
        return self.order_status == "Delivered" and self.return_request is None

    def __repr__(self):
        return f"<Order {self.order_number} ({self.order_status})>"
