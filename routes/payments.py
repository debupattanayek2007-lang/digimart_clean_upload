from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import current_user
from utils.decorators import active_account_required
from models.payment import Payment
from services.cart_service import CartService
from integrations.payment_gateway import PaymentGateway

payments_bp = Blueprint("payments", __name__)


@payments_bp.route("/history")
@active_account_required
def history():
    payments = (
        Payment.query.filter_by(user_id=current_user.id)
        .order_by(Payment.created_at.desc())
        .all()
    )
    return render_template("customer/payment.html", payments=payments)


@payments_bp.route("/create-razorpay-order", methods=["POST"])
@active_account_required
def create_razorpay_order():
    data = request.get_json(silent=True) or {}
    coupon = (data.get("coupon_code") or "").strip()
    base_fee = float(current_app.config.get("DEFAULT_DELIVERY_CHARGE", 40.0))
    summary = CartService.get_cart_summary(current_user.id, coupon, base_fee)
    if summary["grand_total"] <= 0:
        return jsonify({"ok": False, "error": "Cart is empty"}), 400

    gw_order = PaymentGateway.create_payment_order(summary["grand_total"])
    return jsonify({"ok": True, **gw_order})
