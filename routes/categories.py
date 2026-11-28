from flask import Blueprint, render_template
from models.category import Category
from models.product import Product

categories_bp = Blueprint("categories", __name__)


@categories_bp.route("/<string:slug>")
def category_products(slug):
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    products = Product.query.filter_by(
        category_id=category.id, is_active=True, approval_status="approved"
    ).all()
    categories = Category.query.filter_by(is_active=True).all()
    return render_template(
        "customer/shop.html",
        products=products,
        categories=categories,
        selected_category=category.id,
        query="",
        pin_code="",
        sort_by="newest",
    )
