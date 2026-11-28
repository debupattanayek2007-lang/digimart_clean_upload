from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from utils.decorators import active_account_required
from services.order_service import OrderService
from services.tracking_service import TrackingService
from models.order import Order
from models.chat_message import ChatMessage
from models.notification import Notification
from database.db import db

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/place", methods=["POST"])
@active_account_required
def place_order():
    address_id = request.form.get("address_id", type=int)
    payment_method = request.form.get("payment_method", "UPI")
    coupon_code = request.form.get("coupon_code", "").strip()

    ok, msg, group_id = OrderService.place_order_from_cart(
        current_user, address_id, payment_method, coupon_code
    )
    flash(msg, "success" if ok else "danger")
    if ok:
        return redirect(url_for("orders.order_success", group_id=group_id))
    return redirect(url_for("cart.checkout"))


@orders_bp.route("/success/<string:group_id>")
@active_account_required
def order_success(group_id):
    orders = Order.query.filter_by(checkout_group_id=group_id, customer_id=current_user.id).all()
    return render_template("customer/order_success.html", orders=orders, group_id=group_id)


@orders_bp.route("/")
@active_account_required
def my_orders():
    orders = (
        Order.query.filter_by(customer_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("customer/my_orders.html", orders=orders)


@orders_bp.route("/<int:order_id>")
@active_account_required
def order_details(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    timeline = TrackingService.get_order_timeline(order)
    return render_template("customer/order_details.html", order=order, timeline=timeline)


@orders_bp.route("/track/<int:order_id>")
@active_account_required
def track_order(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    timeline = TrackingService.get_order_timeline(order)
    return render_template("customer/track_order.html", order=order, timeline=timeline)


@orders_bp.route("/<int:order_id>/cancel", methods=["POST"])
@active_account_required
def cancel_order(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    reason = request.form.get("reason", "Cancelled by customer")
    ok, msg = OrderService.cancel_order(order, reason)
    flash(msg, "info" if ok else "danger")
    return redirect(url_for("orders.order_details", order_id=order.id))


@orders_bp.route("/<int:order_id>/chat", methods=["POST"])
@active_account_required
def send_order_chat(order_id):
    order = Order.query.get_or_404(order_id)
    is_customer = order.customer_id == current_user.id
    is_seller = current_user.seller_profile and order.seller_id == current_user.seller_profile.id

    if not (is_customer or is_seller):
        flash("Unauthorized chat access.", "danger")
        return redirect(url_for("home.index"))

    text = (request.form.get("message") or "").strip()
    if text:
        role = "seller" if is_seller else "customer"
        db.session.add(
            ChatMessage(
                order_id=order.id,
                sender_id=current_user.id,
                sender_role=role,
                message=text,
            )
        )
        recipient_id = order.customer_id if is_seller else order.seller.user_id
        db.session.add(
            Notification(
                user_id=recipient_id,
                title=f"New Message on {order.order_number}",
                message=text[:100],
                link_url=f"/orders/{order.id}" if is_seller else "/seller/orders",
            )
        )
        db.session.commit()
        flash("Message sent!", "success")

    return redirect(request.referrer or url_for("orders.order_details", order_id=order.id))
@orders_bp.route("/<int:order_id>/invoice")
@active_account_required
def download_invoice(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    if order.order_status != "Delivered":
        flash("Tax invoice is generated once the order is Delivered.", "warning")
        return redirect(url_for("orders.order_details", order_id=order.id))
    return render_template("customer/invoice.html", order=order)
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from utils.decorators import active_account_required
from services.order_service import OrderService
from services.tracking_service import TrackingService
from models.order import Order
from models.chat_message import ChatMessage
from models.notification import Notification
from database.db import db

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/place", methods=["POST"])
@active_account_required
def place_order():
    address_id = request.form.get("address_id", type=int)
    payment_method = request.form.get("payment_method", "COD")
    coupon_code = request.form.get("coupon_code", "").strip()
    utr_number = request.form.get("utr_number", "").strip()

    ok, msg, group_id = OrderService.place_order_from_cart(
        current_user, address_id, payment_method, coupon_code, utr_number
    )
    flash(msg, "success" if ok else "danger")
    if ok:
        return redirect(url_for("orders.order_success", group_id=group_id))
    return redirect(url_for("cart.checkout"))


@orders_bp.route("/success/<string:group_id>")
@active_account_required
def order_success(group_id):
    orders = Order.query.filter_by(checkout_group_id=group_id, customer_id=current_user.id).all()
    return render_template("customer/order_success.html", orders=orders, group_id=group_id)


@orders_bp.route("/")
@active_account_required
def my_orders():
    orders = (
        Order.query.filter_by(customer_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("customer/my_orders.html", orders=orders)


@orders_bp.route("/<int:order_id>")
@active_account_required
def order_details(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    timeline = TrackingService.get_order_timeline(order)
    return render_template("customer/order_details.html", order=order, timeline=timeline)


@orders_bp.route("/track/<int:order_id>")
@active_account_required
def track_order(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    timeline = TrackingService.get_order_timeline(order)
    return render_template("customer/track_order.html", order=order, timeline=timeline)


@orders_bp.route("/<int:order_id>/cancel", methods=["POST"])
@active_account_required
def cancel_order(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    reason = request.form.get("reason", "Cancelled by customer")
    ok, msg = OrderService.cancel_order(order, reason)
    flash(msg, "info" if ok else "danger")
    return redirect(url_for("orders.order_details", order_id=order.id))


@orders_bp.route("/<int:order_id>/invoice")
@active_account_required
def download_invoice(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    if order.order_status != "Delivered":
        flash("Tax invoice is generated once the order is Delivered.", "warning")
        return redirect(url_for("orders.order_details", order_id=order.id))
    return render_template("customer/invoice.html", order=order)


@orders_bp.route("/<int:order_id>/chat", methods=["POST"])
@active_account_required
def send_order_chat(order_id):
    order = Order.query.get_or_404(order_id)
    is_customer = order.customer_id == current_user.id
    is_seller = current_user.seller_profile and order.seller_id == current_user.seller_profile.id

    if not (is_customer or is_seller):
        flash("Unauthorized chat access.", "danger")
        return redirect(url_for("home.index"))

    text = (request.form.get("message") or "").strip()
    if text:
        role = "seller" if is_seller else "customer"
        db.session.add(
            ChatMessage(
                order_id=order.id,
                sender_id=current_user.id,
                sender_role=role,
                message=text,
            )
        )
        recipient_id = order.customer_id if is_seller else order.seller.user_id
        db.session.add(
            Notification(
                user_id=recipient_id,
                title=f"New Message on {order.order_number}",
                message=text[:100],
                link_url=f"/orders/{order.id}" if is_seller else "/seller/orders",
            )
        )
        db.session.commit()
        flash("Message sent!", "success")

    return redirect(request.referrer or url_for("orders.order_details", order_id=order.id))
