import json
from datetime import datetime
from database.db import db


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    product_code = db.Column(db.String(25), unique=True, nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("sellers.id", ondelete="CASCADE"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)

    name = db.Column(db.String(200), nullable=False, index=True)
    slug = db.Column(db.String(220), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    discount_percent = db.Column(db.Float, default=0.0)
    weight_grams = db.Column(db.Integer, default=0)
    dimensions = db.Column(db.String(80))
    serviceable_pins = db.Column(db.Text, default="ALL")
    images_json = db.Column(db.Text, default="[]")

    approval_status = db.Column(db.String(30), default="approved")  # pending | approved | rejected
    is_active = db.Column(db.Boolean, default=True)
    rating_avg = db.Column(db.Float, default=0.0)
    review_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    inventory = db.relationship("Inventory", backref="product", uselist=False, cascade="all, delete-orphan")
    reviews = db.relationship("Review", backref="product", lazy=True, cascade="all, delete-orphan")

    @property
    def selling_price(self) -> float:
        if self.discount_percent and self.discount_percent > 0:
            return round(self.price * (1 - self.discount_percent / 100.0), 2)
        return round(self.price, 2)

    @property
    def images(self) -> list:
        try:
            imgs = json.loads(self.images_json or "[]")
            return imgs if imgs else ["products/placeholder.png"]
        except json.JSONDecodeError:
            return ["products/placeholder.png"]

    @property
    def primary_image(self) -> str:
        return self.images[0]

    @property
    def stock_available(self) -> int:
        return self.inventory.stock_quantity if self.inventory else 0

    def is_deliverable_to(self, pin_code: str) -> bool:
        if not self.serviceable_pins or self.serviceable_pins.strip().upper() == "ALL":
            return True
        allowed = [p.strip() for p in self.serviceable_pins.split(",")]
        return str(pin_code).strip() in allowed

    def __repr__(self):
        return f"<Product {self.product_code} - {self.name}>"
