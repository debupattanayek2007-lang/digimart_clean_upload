from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from utils.decorators import active_account_required
from services.user_service import UserService
from services.product_service import ProductService
from services.wallet_service import WalletService
from integrations.payment_gateway import PaymentGateway
from models.order import Order
from models.category import Category
from models.transaction import Transaction
from models.wishlist import Wishlist
from database.db import db

customer_bp = Blueprint("customer", __name__)


@customer_bp.route("/dashboard")
@active_account_required
def dashboard():
    recent_orders = (
        Order.query.filter_by(customer_id=current_user.id)
        .order_by(Order.created_at.desc())
        .limit(5)
        .all()
    )
    wishlist_count = Wishlist.query.filter_by(user_id=current_user.id).count()
    return render_template(
        "customer/dashboard.html",
        recent_orders=recent_orders,
        wishlist_count=wishlist_count,
    )


@customer_bp.route("/shop")
def shop():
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


@customer_bp.route("/profile")
@active_account_required
def profile():
    return render_template("customer/profile.html")


@customer_bp.route("/profile/edit", methods=["GET", "POST"])
@active_account_required
def edit_profile():
    if request.method == "POST":
        current_user.full_name = (request.form.get("full_name") or current_user.full_name).strip()
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("customer.profile"))
    return render_template("customer/edit_profile.html")


@customer_bp.route("/addresses")
@active_account_required
def addresses():
    return render_template("customer/addresses.html", addresses=current_user.addresses)


@customer_bp.route("/addresses/add", methods=["GET", "POST"])
@active_account_required
def add_address():
    if request.method == "POST":
        ok, msg = UserService.add_address(current_user.id, request.form)
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect(url_for("customer.addresses"))
    return render_template("customer/add_address.html")


@customer_bp.route("/wallet")
@active_account_required
def wallet():
    txns = (
        Transaction.query.filter_by(user_id=current_user.id, role_context="customer")
        .order_by(Transaction.created_at.desc())
        .all()
    )
    return render_template("customer/wallet.html", transactions=txns)


@customer_bp.route("/wallet/topup", methods=["POST"])
@active_account_required
def wallet_topup():
    amt = request.form.get("amount", type=float) or 0.0
    if amt < 50 or amt > 50000:
        flash("Enter a valid top-up amount between ₹50 and ₹50,000.", "danger")
        return redirect(url_for("customer.wallet"))

    gw = PaymentGateway.create_payment_order(amt, receipt=f"WLT-{current_user.id}")
    verify = PaymentGateway.verify_payment(gw["gateway_order_id"], "UPI")
    if verify["verified"]:
        WalletService.credit_wallet(
            current_user.id,
            amt,
            f"Wallet Top-Up via Gateway ({verify['gateway_ref']})",
            verify["gateway_ref"],
        )
        db.session.commit()
        flash(f"₹{amt:,.2f} added to your Digital Market Wallet!", "success")
    return redirect(url_for("customer.wallet"))
