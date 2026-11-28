from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import current_user
from utils.decorators import active_account_required
from utils.constants import PAYMENT_METHODS
from services.cart_service import CartService

cart_bp = Blueprint("cart", __name__)


@cart_bp.route("/")
@active_account_required
def view_cart():
    coupon_code = request.args.get("coupon", "").strip()
    base_fee = float(current_app.config.get("DEFAULT_DELIVERY_CHARGE", 40.0))
    summary = CartService.get_cart_summary(current_user.id, coupon_code, base_fee)
    return render_template("customer/cart.html", summary=summary)


@cart_bp.route("/add/<int:product_id>", methods=["POST"])
@active_account_required
def add_item(product_id):
    qty = request.form.get("quantity", 1, type=int)
    ok, msg = CartService.add_to_cart(current_user.id, product_id, max(1, qty))
    flash(msg, "success" if ok else "warning")
    return redirect(request.referrer or url_for("cart.view_cart"))


@cart_bp.route("/update/<int:item_id>", methods=["POST"])
@active_account_required
def update_item(item_id):
    qty = request.form.get("quantity", 0, type=int)
    ok, msg = CartService.update_quantity(current_user.id, item_id, qty)
    flash(msg, "info" if ok else "danger")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/checkout")
@active_account_required
def checkout():
    coupon_code = request.args.get("coupon", "").strip()
    base_fee = float(current_app.config.get("DEFAULT_DELIVERY_CHARGE", 40.0))
    summary = CartService.get_cart_summary(current_user.id, coupon_code, base_fee)
    if not summary["items"]:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("customer.shop"))
    return render_template(
        "customer/checkout.html",
        summary=summary,
        addresses=current_user.addresses,
        payment_methods=PAYMENT_METHODS,
    )
