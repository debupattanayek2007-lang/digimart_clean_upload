from datetime import datetime
from database.db import db


class DeliveryPartner(db.Model):
    __tablename__ = "delivery_partners"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    partner_code = db.Column(db.String(20), unique=True, nullable=False)
    vehicle_type = db.Column(db.String(50), nullable=False)
    vehicle_number = db.Column(db.String(40))
    driving_license_no = db.Column(db.String(60))
    identity_doc_path = db.Column(db.String(255))
    service_pin_codes = db.Column(db.Text, nullable=False)

    bank_details = db.Column(db.String(150))
    upi_id = db.Column(db.String(80))

    approval_status = db.Column(db.String(30), default="pending")  # pending | approved | rejected | suspended
    is_online = db.Column(db.Boolean, default=False)
    current_lat = db.Column(db.Float, nullable=True)
    current_lng = db.Column(db.Float, nullable=True)

    # Financial Ledger
    withdrawable_balance = db.Column(db.Float, default=0.0)
    total_earned = db.Column(db.Float, default=0.0)
    completed_deliveries = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    deliveries = db.relationship("Delivery", backref="partner", lazy=True)

    def serves_pin(self, pin_code: str) -> bool:
        pins = [p.strip() for p in (self.service_pin_codes or "").split(",") if p.strip()]
        return "ALL" in pins or str(pin_code).strip() in pins

    def __repr__(self):
        return f"<DeliveryPartner {self.partner_code}>"
