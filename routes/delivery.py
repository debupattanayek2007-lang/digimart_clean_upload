from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user
from utils.decorators import active_account_required, delivery_required
from utils.image_handler import save_private_document
from utils.constants import VEHICLE_TYPES
from services.user_service import UserService
from services.delivery_service import DeliveryService
from services.withdrawal_service import WithdrawalService
from models.delivery import Delivery
from models.order import Order
from models.transaction import Transaction
from models.withdrawal import Withdrawal
from database.db import db

delivery_bp = Blueprint("delivery", __name__)


@delivery_bp.route("/register", methods=["GET", "POST"])
@active_account_required
def register():
    if current_user.delivery_profile:
        return redirect(url_for("delivery.dashboard"))

    if request.method == "POST":
        doc_file = request.files.get("identity_doc")
        saved_doc = save_private_document(doc_file)
        ok, msg = UserService.register_delivery_role(current_user, request.form, doc_path=saved_doc)
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect(url_for("delivery.verification_status"))

    return render_template("delivery/registration.html", vehicle_types=VEHICLE_TYPES)


@delivery_bp.route("/verification")
@active_account_required
def verification_status():
    if not current_user.delivery_profile:
        return redirect(url_for("delivery.register"))
    return render_template("delivery/verification.html", partner=current_user.delivery_profile)


@delivery_bp.route("/dashboard")
@delivery_required
def dashboard():
    partner = current_user.delivery_profile
    available_jobs = DeliveryService.get_available_jobs(partner)
    active_deliveries = (
        Delivery.query.filter_by(delivery_partner_id=partner.id)
        .filter(Delivery.status != "delivered")
        .all()
    )
    return render_template(
        "delivery/dashboard.html",
        partner=partner,
        available_jobs=available_jobs,
        active_deliveries=active_deliveries,
    )


@delivery_bp.route("/toggle-online", methods=["POST"])
@delivery_required
def toggle_online():
    partner = current_user.delivery_profile
    partner.is_online = not partner.is_online
    db.session.commit()
    state = "ONLINE" if partner.is_online else "OFFLINE"
    flash(f"You are now {state}.", "info")
    return redirect(url_for("delivery.dashboard"))


@delivery_bp.route("/jobs/<int:delivery_id>/accept", methods=["POST"])
@delivery_required
def accept_job(delivery_id):
    ok, msg = DeliveryService.accept_job(delivery_id, current_user.delivery_profile)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("delivery.dashboard"))


@delivery_bp.route("/deliveries/<int:delivery_id>/stage", methods=["POST"])
@delivery_required
def update_stage(delivery_id):
    stage = request.form.get("stage")
    ok, msg = DeliveryService.update_transit_stage(
        delivery_id, current_user.delivery_profile.id, stage
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("delivery.dashboard"))


@delivery_bp.route("/deliveries/<int:delivery_id>/confirm-otp", methods=["POST"])
@delivery_required
def confirm_otp(delivery_id):
    otp = request.form.get("delivery_otp")
    ok, msg = DeliveryService.confirm_delivery_with_otp(
        delivery_id, current_user.delivery_profile, otp
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("delivery.dashboard"))


@delivery_bp.route("/history")
@delivery_required
def delivery_history():
    partner = current_user.delivery_profile
    completed = Delivery.query.filter_by(delivery_partner_id=partner.id, status="delivered").all()
    return render_template("delivery/delivery_history.html", deliveries=completed)


@delivery_bp.route("/earnings")
@delivery_required
def earnings():
    partner = current_user.delivery_profile
    txns = (
        Transaction.query.filter_by(user_id=current_user.id, role_context="delivery")
        .order_by(Transaction.created_at.desc())
        .all()
    )
    return render_template("delivery/earnings.html", partner=partner, transactions=txns)


@delivery_bp.route("/withdrawals", methods=["GET", "POST"])
@delivery_required
def withdrawals():
    if request.method == "POST":
        amt = request.form.get("amount", type=float)
        ok, msg = WithdrawalService.request_withdrawal(current_user, "delivery", amt)
        flash(msg, "success" if ok else "danger")
    history = (
        Withdrawal.query.filter_by(user_id=current_user.id, role_type="delivery")
        .order_by(Withdrawal.created_at.desc())
        .all()
    )
    return render_template(
        "delivery/withdrawals.html",
        partner=current_user.delivery_profile,
        withdrawals=history,
    )


# ==================== LIVE GPS TRACKING API ENDPOINTS ====================
@delivery_bp.route("/api/update-gps", methods=["POST"])
@delivery_required
def update_gps():
    """Receive live GPS latitude & longitude from the Delivery Partner's browser."""
    data = request.get_json(silent=True) or {}
    lat = data.get("lat")
    lng = data.get("lng")

    if lat is None or lng is None:
        return jsonify({"ok": False, "error": "Missing coordinates"}), 400

    partner = current_user.delivery_profile
    partner.current_lat = float(lat)
    partner.current_lng = float(lng)
    db.session.commit()
    return jsonify({"ok": True, "lat": partner.current_lat, "lng": partner.current_lng})


@delivery_bp.route("/api/order-gps/<int:order_id>")
@active_account_required
def get_order_gps(order_id):
    """Return live rider GPS coordinates for a customer's active order."""
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    if not order.delivery or not order.delivery.partner:
        return jsonify({"assigned": False})

    partner = order.delivery.partner
    return jsonify(
        {
            "assigned": True,
            "partner_name": partner.user.full_name,
            "vehicle": f"{partner.vehicle_type} ({partner.vehicle_number or 'N/A'})",
            "status": order.order_status,
            "lat": partner.current_lat,
            "lng": partner.current_lng,
        }
    )
