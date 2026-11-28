from datetime import datetime
from database.db import db


class SitePage(db.Model):
    __tablename__ = "site_pages"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)  # about | contact | privacy | terms
    title = db.Column(db.String(150), nullable=False)
    content = db.Column(db.Text, nullable=False)
    contact_email = db.Column(db.String(150), default="support@digimart.com")
    contact_phone = db.Column(db.String(40), default="+91 98300 00000")
    contact_hours = db.Column(db.String(120), default="Mon – Sun, 8:00 AM – 10:00 PM IST")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
