from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from utils.decorators import admin_required
from services.report_service import ReportService
from services.withdrawal_service import WithdrawalService
from services.delivery_service import DeliveryService
from models.user import User
from models.seller import Seller
from models.delivery_partner import DeliveryPartner
from models.product import Product
from models.category import Category
from models.order import Order
from models.delivery import Delivery
from models.withdrawal import Withdrawal
from models.support_ticket import SupportTicket
from utils.helpers import slugify_text
from database.db import db

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    kpis = ReportService.get_admin_kpis()
    pending_sellers = Seller.query.filter_by(approval_status="pending").all()
    pending_riders = DeliveryPartner.query.filter_by(approval_status="pending").all()
    pending_withdrawals = Withdrawal.query.filter_by(status="pending").all()
    return render_template(
        "admin/dashboard.html",
        kpis=kpis,
        pending_sellers=pending_sellers,
        pending_riders=pending_riders,
        pending_withdrawals=pending_withdrawals,
    )


@admin_bp.route("/users")
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/toggle-block", methods=["POST"])
@admin_required
def toggle_block_user(user_id):
    user = User.query.get_or_404(user_id)
    if not user.is_admin:
        user.is_blocked = not user.is_blocked
        db.session.commit()
        flash(f"User {user.public_uid} block status updated.", "info")
    return redirect(url_for("admin.users"))


@admin_bp.route("/sellers")
@admin_required
def sellers():
    all_sellers = Seller.query.order_by(Seller.created_at.desc()).all()
    return render_template("admin/sellers.html", sellers=all_sellers)


@admin_bp.route("/sellers/<int:seller_id>/decision", methods=["POST"])
@admin_required
def seller_decision(seller_id):
    seller = Seller.query.get_or_404(seller_id)
    decision = request.form.get("decision")
    comm_rate = request.form.get("custom_commission_rate", type=float)
    if decision in {"approved", "rejected", "suspended"}:
        seller.approval_status = decision
    if comm_rate is not None:
        seller.custom_commission_rate = comm_rate
    db.session.commit()
    flash(f"Seller {seller.shop_name} updated to '{seller.approval_status}'.", "success")
    return redirect(url_for("admin.sellers"))


@admin_bp.route("/delivery-partners")
@admin_required
def delivery_partners():
    partners = DeliveryPartner.query.order_by(DeliveryPartner.created_at.desc()).all()
    return render_template("admin/delivery_partners.html", partners=partners)


@admin_bp.route("/delivery-partners/<int:partner_id>/decision", methods=["POST"])
@admin_required
def delivery_decision(partner_id):
    partner = DeliveryPartner.query.get_or_404(partner_id)
    decision = request.form.get("decision")
    if decision in {"approved", "rejected", "suspended"}:
        partner.approval_status = decision
        db.session.commit()
        flash(f"Delivery Partner {partner.partner_code} status: {decision}.", "success")
    return redirect(url_for("admin.delivery_partners"))


@admin_bp.route("/products")
@admin_required
def products():
    all_products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template("admin/products.html", products=all_products)


@admin_bp.route("/products/<int:product_id>/decision", methods=["POST"])
@admin_required
def product_decision(product_id):
    product = Product.query.get_or_404(product_id)
    status = request.form.get("approval_status")
    if status in {"approved", "rejected"}:
        product.approval_status = status
        product.is_active = status == "approved"
        db.session.commit()
        flash(f"Product '{product.name}' marked {status}.", "info")
    return redirect(url_for("admin.products"))


@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        desc = (request.form.get("description") or "").strip()
        if name:
            db.session.add(Category(name=name, slug=slugify_text(name), description=desc))
            db.session.commit()
            flash(f"Category '{name}' added.", "success")
    all_cats = Category.query.all()
    return render_template("admin/categories.html", categories=all_cats)


@admin_bp.route("/orders")
@admin_required
def orders():
    all_orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template("admin/orders.html", orders=all_orders)


@admin_bp.route("/deliveries/<int:delivery_id>/auto-assign", methods=["POST"])
@admin_required
def auto_assign_delivery(delivery_id):
    delivery = Delivery.query.get_or_404(delivery_id)
    ok, msg = DeliveryService.auto_assign_partner(delivery)
    flash(msg, "success" if ok else "warning")
    return redirect(url_for("admin.orders"))


@admin_bp.route("/withdrawals", methods=["GET", "POST"])
@admin_required
def withdrawals():
    if request.method == "POST":
        wd_id = request.form.get("withdrawal_id", type=int)
        action = request.form.get("action")
        note = request.form.get("admin_note", "")
        ok, msg = WithdrawalService.process_withdrawal(wd_id, action, note)
        flash(msg, "success" if ok else "danger")
    all_wd = Withdrawal.query.order_by(Withdrawal.created_at.desc()).all()
    return render_template("admin/withdrawals.html", withdrawals=all_wd)


@admin_bp.route("/settings", methods=["GET", "POST"])
@admin_required
def settings():
    from routes.home import get_or_init_page

    pages = {slug: get_or_init_page(slug) for slug in ("about", "contact", "privacy", "terms")}

    if request.method == "POST":
        form_type = request.form.get("form_type", "fees")
        if form_type == "fees":
            comm = request.form.get("commission_percent", type=float)
            del_fee = request.form.get("delivery_charge", type=float)
            if comm is not None:
                current_app.config["DEFAULT_COMMISSION_PERCENT"] = comm
            if del_fee is not None:
                current_app.config["DEFAULT_DELIVERY_CHARGE"] = del_fee
            flash("Platform commission and delivery rates updated.", "success")
        elif form_type == "cms_page":
            slug = request.form.get("slug")
            if slug in pages:
                page = pages[slug]
                page.title = (request.form.get("title") or page.title).strip()
                page.content = (request.form.get("content") or "").strip()
                if slug == "contact":
                    page.contact_email = (request.form.get("contact_email") or "").strip()
                    page.contact_phone = (request.form.get("contact_phone") or "").strip()
                    page.contact_hours = (request.form.get("contact_hours") or "").strip()
                db.session.commit()
                flash(f"'{page.title}' page updated and published live!", "success")

    return render_template("admin/settings.html", pages=pages)


@admin_bp.route("/reports")
@admin_required
def reports():
    kpis = ReportService.get_admin_kpis()
    return render_template("admin/reports.html", kpis=kpis)


@admin_bp.route("/support-tickets", methods=["GET", "POST"])
@admin_required
def support_tickets():
    if request.method == "POST":
        t_id = request.form.get("ticket_id", type=int)
        reply = request.form.get("admin_reply", "")
        ticket = SupportTicket.query.get(t_id)
        if ticket:
            ticket.admin_reply = reply
            ticket.status = "resolved"
            db.session.commit()
            flash(f"Ticket {ticket.ticket_uid} resolved.", "success")
    tickets = SupportTicket.query.order_by(SupportTicket.created_at.desc()).all()
    return render_template("admin/support_tickets.html", tickets=tickets)
