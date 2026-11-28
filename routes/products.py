from flask import Blueprint, render_template, request
from models.product import Product
from models.category import Category
from services.product_service import ProductService

products_bp = Blueprint("products", __name__)


@products_bp.route("/")
def list_products():
    q = request.args.get("q", "")
    cat_id = request.args.get("category", type=int)
    pin = request.args.get("pin", "")
    sort_by = request.args.get("sort", "newest")
    products = ProductService.search_products(q, cat_id, pin, sort_by)
    categories = Category.query.filter_by(is_active=True).all()
    return render_template(
        "customer/shop.html",
        products=products,
        categories=categories,
        selected_category=cat_id,
        query=q,
        pin_code=pin,
        sort_by=sort_by,
    )


@products_bp.route("/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    related = (
        Product.query.filter(
            Product.category_id == product.category_id,
            Product.id != product.id,
            Product.is_active.is_(True),
        )
        .limit(4)
        .all()
    )
    return render_template("customer/product_details.html", product=product, related_products=related)
