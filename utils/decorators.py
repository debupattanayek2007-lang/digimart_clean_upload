from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user, login_required


def active_account_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.is_blocked:
            flash("Your account has been suspended by the administrator.", "danger")
            return redirect(url_for("auth.logout"))
        return f(*args, **kwargs)

    return decorated


def seller_required(f):
    @wraps(f)
    @active_account_required
    def decorated(*args, **kwargs):
        if not current_user.seller_profile:
            flash("Complete seller registration to access the Seller Dashboard.", "info")
            return redirect(url_for("seller.register"))
        if current_user.seller_profile.approval_status != "approved":
            flash(
                f"Your seller account status is '{current_user.seller_profile.approval_status}'.",
                "warning",
            )
            return redirect(url_for("seller.verification_status"))
        return f(*args, **kwargs)

    return decorated


def delivery_required(f):
    @wraps(f)
    @active_account_required
    def decorated(*args, **kwargs):
        if not current_user.delivery_profile:
            flash("Register as a Delivery Partner to access delivery jobs.", "info")
            return redirect(url_for("delivery.register"))
        if current_user.delivery_profile.approval_status != "approved":
            flash(
                f"Your delivery partner status is '{current_user.delivery_profile.approval_status}'.",
                "warning",
            )
            return redirect(url_for("delivery.verification_status"))
        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    @wraps(f)
    @active_account_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash("Administrator privileges are required for that section.", "danger")
            return redirect(url_for("home.index"))
        return f(*args, **kwargs)

    return decorated
