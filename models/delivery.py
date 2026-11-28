from datetime import datetime
from database.db import db


class Delivery(db.Model):
    __tablename__ = "deliveries"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id", ondelete="CASCADE"), unique=True, nullable=False)
    delivery_partner_id = db.Column(db.Integer, db.ForeignKey("delivery_partners.id"), nullable=True)

    pickup_address = db.Column(db.Text, nullable=False)
    drop_address = db.Column(db.Text, nullable=False)
    drop_pin_code = db.Column(db.String(15), nullable=False, index=True)
    delivery_fee = db.Column(db.Float, nullable=False)
    assignment_mode = db.Column(db.String(20), default="manual")  # auto | manual
    status = db.Column(db.String(40), default="awaiting_pickup")  # awaiting_pickup | assigned | picked_up | out_for_delivery | delivered

    picked_up_at = db.Column(db.DateTime, nullable=True)
    delivered_at = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f"<Delivery Order={self.order_id} Status={self.status}>"
