from datetime import datetime
from database.db import db


class Address(db.Model):
    __tablename__ = "addresses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    label = db.Column(db.String(50), default="Home")
    recipient_name = db.Column(db.String(120), nullable=False)
    mobile = db.Column(db.String(20), nullable=False)
    street_address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(80), nullable=False)
    state = db.Column(db.String(80), nullable=False)
    pin_code = db.Column(db.String(15), nullable=False, index=True)
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def formatted(self) -> str:
        return f"{self.street_address}, {self.city}, {self.state} - {self.pin_code}"

    def __repr__(self):
        return f"<Address {self.label} ({self.pin_code})>"
