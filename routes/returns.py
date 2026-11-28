from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from utils.decorators import active_account_required
from services.refund_service import RefundService
from models.order import Order
from models.return_request import ReturnRequest

returns_bp = Blueprint("returns", __name__)


@returns_bp.route("/")
@active_account_required
def index():
    requests = (
        ReturnRequest.query.filter_by(customer_id=current_user.id)
        .order_by(ReturnRequest.created_at.desc())
        .all()
    )
    return render_template("customer/returns.html", return_requests=requests)


@returns_bp.route("/request/<int:order_id>", methods=["POST"])
@active_account_required
def request_return(order_id):
    order = Order.query.filter_by(id=order_id, customer_id=current_user.id).first_or_404()
    reason = request.form.get("reason", "")
    ok, msg = RefundService.create_return_request(order, current_user.id, reason)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("returns.index"))
