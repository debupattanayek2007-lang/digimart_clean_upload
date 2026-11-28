import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template
from flask_login import LoginManager
from config import config_by_name
from database.db import db

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access your marketplace account."
login_manager.login_message_category = "warning"


def ensure_directories(app: Flask) -> None:
    """Create required upload and log folders if they do not exist."""
    folders = [
        app.config["PRODUCT_UPLOAD_FOLDER"],
        app.config["PROFILE_UPLOAD_FOLDER"],
        app.config["PRIVATE_DOCUMENT_FOLDER"],
        os.path.join(app.root_path, "logs"),
        os.path.join(app.root_path, "database"),
    ]
    for folder in folders:
        os.makedirs(folder, exist_ok=True)


def configure_logging(app: Flask) -> None:
    """Configure rotating file logs in logs/app.log."""
    log_path = os.path.join(app.root_path, "logs", "app.log")
    handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=5)
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )
    handler.setFormatter(formatter)
    if not app.logger.handlers:
        app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)


def register_blueprints(app: Flask) -> None:
    """Register all modular route blueprints."""
    from routes.auth import auth_bp
    from routes.home import home_bp
    from routes.customer import customer_bp
    from routes.seller import seller_bp
    from routes.delivery import delivery_bp
    from routes.admin import admin_bp
    from routes.products import products_bp
    from routes.categories import categories_bp
    from routes.cart import cart_bp
    from routes.orders import orders_bp
    from routes.payments import payments_bp
    from routes.reviews import reviews_bp
    from routes.wishlist import wishlist_bp
    from routes.notifications import notifications_bp
    from routes.returns import returns_bp
    from routes.support import support_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(customer_bp, url_prefix="/customer")
    app.register_blueprint(seller_bp, url_prefix="/seller")
    app.register_blueprint(delivery_bp, url_prefix="/delivery")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(products_bp, url_prefix="/products")
    app.register_blueprint(categories_bp, url_prefix="/categories")
    app.register_blueprint(cart_bp, url_prefix="/cart")
    app.register_blueprint(orders_bp, url_prefix="/orders")
    app.register_blueprint(payments_bp, url_prefix="/payments")
    app.register_blueprint(reviews_bp, url_prefix="/reviews")
    app.register_blueprint(wishlist_bp, url_prefix="/wishlist")
    app.register_blueprint(notifications_bp, url_prefix="/notifications")
    app.register_blueprint(returns_bp, url_prefix="/returns")
    app.register_blueprint(support_bp, url_prefix="/support")


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        db.session.rollback()
        return render_template("500.html"), 500


def register_template_helpers(app: Flask) -> None:
    @app.template_filter("currency")
    def currency_filter(value):
        try:
            return f"₹{float(value):,.2f}"
        except (TypeError, ValueError):
            return "₹0.00"


def create_app(config_name: str = None) -> Flask:
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    ensure_directories(app)
    configure_logging(app)

    db.init_app(app)
    login_manager.init_app(app)

    from models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    register_blueprints(app)
    register_error_handlers(app)
    register_template_helpers(app)

    with app.app_context():
        import models  # noqa: F401
        db.create_all()

    return app
