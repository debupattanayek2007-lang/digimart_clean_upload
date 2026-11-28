from datetime import datetime
from database.db import db


class ReturnRequest(db.Model):
    __tablename__ = "return_requests"

    id = db.Column(db.Integer, primary_key=True)
    return_uid = db.Column(db.String(30), unique=True, nullable=False)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default="requested")  # requested | approved | rejected | completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    customer = db.relationship("User", lazy=True)

    def __repr__(self):
        return f"<ReturnRequest {self.return_uid} ({self.status})>"
