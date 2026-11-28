import json
from database.db import db
from models.product import Product
from models.inventory import Inventory
from utils.helpers import generate_uid, slugify_text
from utils.validators import validate_real_discount


class ProductService:
    @staticmethod
    def create_product(seller_id: int, form_data: dict, image_paths: list) -> tuple[bool, str, Product | None]:
        name = (form_data.get("name") or "").strip()
        category_id = int(form_data.get("category_id") or 0)
        description = (form_data.get("description") or "").strip()
        price = float(form_data.get("price") or 0)
        discount_percent = float(form_data.get("discount_percent") or 0)
        stock_qty = int(form_data.get("stock_quantity") or 0)
        weight_grams = int(form_data.get("weight_grams") or 0)
        dimensions = (form_data.get("dimensions") or "").strip()
        serviceable_pins = (form_data.get("serviceable_pins") or "ALL").strip().upper()

        if len(name) < 3 or len(description) < 15 or category_id <= 0:
            return False, "Provide a genuine product title, category, and detailed description (min 15 chars).", None

        ok_disc, disc_msg = validate_real_discount(price, discount_percent)
        if not ok_disc:
            return False, disc_msg, None

        if not image_paths:
            return False, "You must upload at least one real product photograph.", None

        if stock_qty <= 0:
            return False, "Initial stock quantity must be at least 1 unit.", None

        product = Product(
            product_code=generate_uid("PRD"),
            seller_id=seller_id,
            category_id=category_id,
            name=name,
            slug=slugify_text(name),
            description=description,
            price=round(price, 2),
            discount_percent=round(discount_percent, 2),
            weight_grams=weight_grams,
            dimensions=dimensions,
            serviceable_pins=serviceable_pins or "ALL",
            images_json=json.dumps(image_paths),
            approval_status="pending",  # Admin verifies authenticity before going live
            is_active=True,
        )
        db.session.add(product)
        db.session.flush()

        db.session.add(Inventory(product_id=product.id, stock_quantity=stock_qty))
        db.session.commit()
        return True, "Product submitted for Admin authenticity verification!", product

    @staticmethod
    def search_products(query: str = "", category_id: int = None, pin_code: str = "", sort_by: str = "newest"):
        q = Product.query.filter_by(is_active=True, approval_status="approved")
        if query:
            like_term = f"%{query.strip()}%"
            q = q.filter(Product.name.ilike(like_term) | Product.description.ilike(like_term))
        if category_id:
            q = q.filter(Product.category_id == category_id)

        if sort_by == "price_asc":
            q = q.order_by(Product.price.asc())
        elif sort_by == "price_desc":
            q = q.order_by(Product.price.desc())
        elif sort_by == "rating":
            q = q.order_by(Product.rating_avg.desc())
        else:
            q = q.order_by(Product.created_at.desc())

        results = q.all()
        if pin_code:
            results = [p for p in results if p.is_deliverable_to(pin_code)]
        return results
