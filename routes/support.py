from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from utils.decorators import active_account_required
from models.support_ticket import SupportTicket
from utils.helpers import generate_uid
from database.db import db

support_bp = Blueprint("support", __name__)


@support_bp.route("/", methods=["GET", "POST"])
@active_account_required
def index():
    if request.method == "POST":
        subject = (request.form.get("subject") or "").strip()
        message = (request.form.get("message") or "").strip()
        order_id = request.form.get("order_id", type=int)
        if subject and message:
            ticket = SupportTicket(
                ticket_uid=generate_uid("TKT"),
                user_id=current_user.id,
                order_id=order_id if order_id else None,
                subject=subject,
                message=message,
            )
            db.session.add(ticket)
            db.session.commit()
            flash(f"Support ticket {ticket.ticket_uid} submitted!", "success")
            return redirect(url_for("support.index"))

    tickets = (
        SupportTicket.query.filter_by(user_id=current_user.id)
        .order_by(SupportTicket.created_at.desc())
        .all()
    )
    return render_template("customer/support.html", tickets=tickets)
