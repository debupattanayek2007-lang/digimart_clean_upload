import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration for Digital Market unified multi-role platform."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-fallback-secret-key-digital-market")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'database', 'digital_market.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session & Security
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # File Upload Paths & Limits (16 MB max)
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    PRODUCT_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "products")
    PROFILE_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "profiles")
    PRIVATE_DOCUMENT_FOLDER = os.path.join(BASE_DIR, "uploads_private", "shop_documents")
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    ALLOWED_DOC_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}

    # Marketplace Business Rules
    DEFAULT_COMMISSION_PERCENT = float(os.environ.get("DEFAULT_COMMISSION_PERCENT", 10.0))
    DEFAULT_DELIVERY_CHARGE = float(os.environ.get("DEFAULT_DELIVERY_CHARGE", 40.0))
    RETURN_WINDOW_DAYS = int(os.environ.get("RETURN_WINDOW_DAYS", 7))

    # External Integration Keys
    PAYMENT_GATEWAY_KEY = os.environ.get("PAYMENT_GATEWAY_KEY", "")
    PAYMENT_GATEWAY_SECRET = os.environ.get("PAYMENT_GATEWAY_SECRET", "")
    SMTP_SERVER = os.environ.get("SMTP_SERVER", "://gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
