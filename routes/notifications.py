from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user
from utils.decorators import active_account_required
from models.notification import Notification
from services.notification_service import NotificationService

notifications_bp = Blueprint("notifications", __name__)


@notifications_bp.route("/")
@active_account_required
def index():
    items = (
        Notification.query.filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    return render_template("customer/notifications.html", notifications=items)


@notifications_bp.route("/mark-read", methods=["POST"])
@active_account_required
def mark_read():
    NotificationService.mark_all_read(current_user.id)
    return redirect(url_for("notifications.index"))
