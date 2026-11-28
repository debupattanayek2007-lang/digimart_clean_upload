import os
from werkzeug.security import generate_password_hash
from app import create_app
from database.db import db
from models.user import User
from models.wallet import Wallet
from models.category import Category


def init_production_database():
    app = create_app()
    with app.app_context():
        db.create_all()

        if User.query.first():
            print("Database already initialized.")
            return

        admin_uid = os.environ.get("ADMIN_PUBLIC_UID", "USR-1000").strip().upper()
        admin_email = os.environ.get("ADMIN_EMAIL", "admin@yourdomain.com").strip().lower()
        admin_mobile = os.environ.get("ADMIN_MOBILE", "9830000001").strip()
        admin_password = os.environ.get("ADMIN_PASSWORD", "StrongAdmin#2026")

        admin = User(
            public_uid=admin_uid,
            full_name="Marketplace Administrator",
            email=admin_email,
            mobile=admin_mobile,
            password_hash=generate_password_hash(admin_password),
            is_verified=True,
            is_admin=True,
            active_role="admin",
        )
        db.session.add(admin)
        db.session.flush()
        db.session.add(Wallet(user_id=admin.id, balance=0.0))

        # Clean real-world starter categories
        for name, slug, desc in [
            ("Electronics", "electronics", "Verified electronics, gadgets, and accessories."),
            ("Fashion & Apparel", "fashion", "Authentic clothing, footwear, and lifestyle wear."),
            ("Home & Kitchen", "home-kitchen", "Quality home essentials and appliances."),
            ("Beauty & Personal Care", "beauty-care", "Genuine skincare and wellness products."),
        ]:
            db.session.add(Category(name=name, slug=slug, description=desc, is_active=True))

        db.session.commit()
        print("Clean production database ready!")
        print(f"Admin Unique ID: {admin_uid}")
        print(f"Admin Email:     {admin_email}")


if __name__ == "__main__":
    init_production_database()
