from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from utils.decorators import active_account_required
from models.wishlist import Wishlist
from database.db import db

wishlist_bp = Blueprint("wishlist", __name__)


@wishlist_bp.route("/")
@active_account_required
def view_wishlist():
    items = Wishlist.query.filter_by(user_id=current_user.id).order_by(Wishlist.created_at.desc()).all()
    return render_template("customer/wishlist.html", wishlist_items=items)


@wishlist_bp.route("/toggle/<int:product_id>", methods=["POST"])
@active_account_required
def toggle_wishlist(product_id):
    existing = Wishlist.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash("Removed from wishlist.", "info")
    else:
        db.session.add(Wishlist(user_id=current_user.id, product_id=product_id))
        db.session.commit()
        flash("Saved to your wishlist!", "success")
    return redirect(request.referrer or url_for("wishlist.view_wishlist"))
