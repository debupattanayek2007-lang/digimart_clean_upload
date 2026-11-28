from database.db import db
from models.review import Review
from models.product import Product
from models.order import Order
from models.order_item import OrderItem


class ReviewService:
    @staticmethod
    def add_review(user_id: int, product_id: int, order_id: int, rating: int, comment: str) -> tuple[bool, str]:
        # 1. Verify genuine delivered purchase
        order = Order.query.filter_by(id=order_id, customer_id=user_id, order_status="Delivered").first()
        if not order:
            return False, "Only customers with a confirmed Delivered order can review this product."

        purchased_item = OrderItem.query.filter_by(order_id=order.id, product_id=product_id).first()
        if not purchased_item:
            return False, "This product was not part of your delivered order."

        # 2. Prevent duplicate reviews
        existing = Review.query.filter_by(user_id=user_id, product_id=product_id, order_id=order_id).first()
        if existing:
            return False, "You have already submitted a verified review for this purchase."

        clean_comment = (comment or "").strip()
        if len(clean_comment) < 5:
            return False, "Please write a genuine review (at least 5 characters)."

        rating_val = max(1, min(5, int(rating)))
        review = Review(
            product_id=product_id,
            user_id=user_id,
            order_id=order_id,
            rating=rating_val,
            comment=clean_comment,
        )
        db.session.add(review)
        db.session.flush()

        # 3. Recalculate authentic product rating average
        all_reviews = Review.query.filter_by(product_id=product_id).all()
        product = Product.query.get(product_id)
        if product and all_reviews:
            product.review_count = len(all_reviews)
            product.rating_avg = round(sum(r.rating for r in all_reviews) / len(all_reviews), 2)

        db.session.commit()
        return True, "Verified purchase review published!"
