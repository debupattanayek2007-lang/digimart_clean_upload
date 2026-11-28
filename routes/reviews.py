from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from utils.decorators import active_account_required
from services.review_service import ReviewService
from models.review import Review

reviews_bp = Blueprint("reviews", __name__)


@reviews_bp.route("/")
@active_account_required
def my_reviews():
    reviews = Review.query.filter_by(user_id=current_user.id).order_by(Review.created_at.desc()).all()
    return render_template("customer/reviews.html", reviews=reviews)


@reviews_bp.route("/add", methods=["POST"])
@active_account_required
def add_review():
    product_id = request.form.get("product_id", type=int)
    order_id = request.form.get("order_id", type=int)
    rating = request.form.get("rating", 5, type=int)
    comment = request.form.get("comment", "")
    ok, msg = ReviewService.add_review(current_user.id, product_id, order_id, rating, comment)
    flash(msg, "success" if ok else "warning")
    return redirect(request.referrer or url_for("orders.my_orders"))
