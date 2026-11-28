from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    public_uid = db.Column(db.String(20), unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    mobile = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    profile_photo = db.Column(db.String(255), default="default/avatar.png")

    is_verified = db.Column(db.Boolean, default=False)
    is_blocked = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    active_role = db.Column(db.String(30), default="customer")  # customer | seller | delivery | admin

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    addresses = db.relationship("Address", backref="user", lazy=True, cascade="all, delete-orphan")
    seller_profile = db.relationship("Seller", backref="user", uselist=False, cascade="all, delete-orphan")
    delivery_profile = db.relationship("DeliveryPartner", backref="user", uselist=False, cascade="all, delete-orphan")
    wallet = db.relationship("Wallet", backref="user", uselist=False, cascade="all, delete-orphan")
    cart_items = db.relationship("CartItem", backref="user", lazy=True, cascade="all, delete-orphan")
    customer_orders = db.relationship("Order", foreign_keys="Order.customer_id", backref="customer", lazy=True)
    notifications = db.relationship("Notification", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_approved_seller(self) -> bool:
        return bool(self.seller_profile and self.seller_profile.approval_status == "approved")

    @property
    def is_approved_delivery(self) -> bool:
        return bool(self.delivery_profile and self.delivery_profile.approval_status == "approved")

    @property
    def available_roles(self) -> list:
        roles = ["customer"]
        if self.seller_profile:
            roles.append("seller")
        if self.delivery_profile:
            roles.append("delivery")
        if self.is_admin:
            roles.append("admin")
        return roles

    def __repr__(self):
        return f"<User {self.public_uid} ({self.email})>"
