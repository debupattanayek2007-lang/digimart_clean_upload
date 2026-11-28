from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from utils.decorators import active_account_required, seller_required
from utils.image_handler import save_uploaded_image, save_private_document
from services.user_service import UserService
from services.product_service import ProductService
from services.inventory_service import InventoryService
from services.order_service import OrderService
from services.withdrawal_service import WithdrawalService
from models.category import Category
from models.product import Product
from models.order import Order
from models.transaction import Transaction
from models.withdrawal import Withdrawal
from models.coupon import Coupon
from database.db import db

seller_bp = Blueprint("seller", __name__)


@seller_bp.route("/register", methods=["GET", "POST"])
@active_account_required
def register():
    if current_user.seller_profile:
        return redirect(url_for("seller.dashboard"))

    if request.method == "POST":
        doc_file = request.files.get("verification_doc")
        saved_doc = save_private_document(doc_file)
        ok, msg = UserService.register_seller_role(current_user, request.form, doc_path=saved_doc)
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect(url_for("seller.verification_status"))

    return render_template("seller/registration.html")


@seller_bp.route("/verification")
@active_account_required
def verification_status():
    if not current_user.seller_profile:
        return redirect(url_for("seller.register"))
    return render_template("seller/verification.html", seller=current_user.seller_profile)


@seller_bp.route("/dashboard")
@seller_required
def dashboard():
    seller = current_user.seller_profile
    orders = Order.query.filter_by(seller_id=seller.id).order_by(Order.created_at.desc()).all()
    products = Product.query.filter_by(seller_id=seller.id).all()
    return render_template(
        "seller/dashboard.html",
        seller=seller,
        orders=orders,
        products=products,
    )


@seller_bp.route("/products")
@seller_required
def my_products():
    products = Product.query.filter_by(seller_id=current_user.seller_profile.id).all()
    return render_template("seller/my_products.html", products=products)


@seller_bp.route("/products/add", methods=["GET", "POST"])
@seller_required
def add_product():
    categories = Category.query.filter_by(is_active=True).all()
    if request.method == "POST":
        files = request.files.getlist("product_images")
        saved_images = []
        for f in files:
            path = save_uploaded_image(f, subfolder="products")
            if path:
                saved_images.append(path)
        ok, msg, _ = ProductService.create_product(
            current_user.seller_profile.id, request.form, saved_images
        )
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect(url_for("seller.my_products"))

    return render_template("seller/add_product.html", categories=categories)


@seller_bp.route("/inventory", methods=["GET", "POST"])
@seller_required
def inventory():
    if request.method == "POST":
        prod_id = request.form.get("product_id", type=int)
        new_qty = request.form.get("stock_quantity", type=int)
        ok, msg = InventoryService.update_stock(prod_id, new_qty)
        flash(msg, "success" if ok else "danger")
    products = Product.query.filter_by(seller_id=current_user.seller_profile.id).all()
    return render_template("seller/inventory.html", products=products)


@seller_bp.route("/orders")
@seller_required
def orders():
    seller_orders = (
        Order.query.filter_by(seller_id=current_user.seller_profile.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("seller/orders.html", orders=seller_orders)


@seller_bp.route("/orders/<int:order_id>/status", methods=["POST"])
@seller_required
def update_order_status(order_id):
    next_status = request.form.get("next_status")
    ok, msg = OrderService.update_seller_order_stage(
        order_id, current_user.seller_profile.id, next_status
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("seller.orders"))


@seller_bp.route("/earnings")
@seller_required
def earnings():
    seller = current_user.seller_profile
    txns = (
        Transaction.query.filter_by(user_id=current_user.id, role_context="seller")
        .order_by(Transaction.created_at.desc())
        .all()
    )
    return render_template("seller/earnings.html", seller=seller, transactions=txns)


@seller_bp.route("/withdrawals", methods=["GET", "POST"])
@seller_required
def withdrawals():
    if request.method == "POST":
        amt = request.form.get("amount", type=float)
        ok, msg = WithdrawalService.request_withdrawal(current_user, "seller", amt)
        flash(msg, "success" if ok else "danger")
    history = (
        Withdrawal.query.filter_by(user_id=current_user.id, role_type="seller")
        .order_by(Withdrawal.created_at.desc())
        .all()
    )
    return render_template(
        "seller/withdrawals.html",
        seller=current_user.seller_profile,
        withdrawals=history,
    )


@seller_bp.route("/coupons", methods=["GET", "POST"])
@seller_required
def coupons():
    seller = current_user.seller_profile
    if request.method == "POST":
        code = (request.form.get("code") or "").strip().upper()
        d_type = request.form.get("discount_type", "flat")
        d_val = request.form.get("discount_value", type=float) or 0.0
        min_amt = request.form.get("min_order_amount", type=float) or 0.0
        if code and d_val > 0:
            db.session.add(
                Coupon(
                    code=code,
                    seller_id=seller.id,
                    discount_type=d_type,
                    discount_value=d_val,
                    min_order_amount=min_amt,
                )
            )
            db.session.commit()
            flash(f"Seller promo coupon {code} created!", "success")
    seller_coupons = Coupon.query.filter_by(seller_id=seller.id).all()
    return render_template("seller/coupons.html", coupons=seller_coupons)
