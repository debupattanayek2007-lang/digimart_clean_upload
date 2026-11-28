from flask import Blueprint, render_template
from models.product import Product
from models.category import Category
from models.site_page import SitePage
from database.db import db

home_bp = Blueprint("home", __name__)

DEFAULT_PAGES = {
    "about": {
        "title": "About DigiMart",
        "content": "DigiMart is a unified multi-role commerce ecosystem where one verified ID lets you shop smart, launch a seller store, and earn delivering local parcels.",
    },
    "contact": {
        "title": "Contact DigiMart Support",
        "content": "Need help with an order, seller approval, or delivery payout? Reach out to our support team anytime using the details below.",
    },
    "privacy": {
        "title": "Privacy Policy",
        "content": "We protect your personal data, isolate KYC verification documents in private encrypted storage, and never share customer addresses outside active order fulfillment.",
    },
    "terms": {
        "title": "Terms & Marketplace Settlement Rules",
        "content": "Seller order proceeds remain safely in escrow until doorstep OTP delivery confirmation. Platform commissions and delivery charges follow configured DigiMart rules.",
    },
}


def get_or_init_page(slug: str) -> SitePage:
    page = SitePage.query.filter_by(slug=slug).first()
    if not page:
        defaults = DEFAULT_PAGES.get(slug, {"title": slug.title(), "content": ""})
        page = SitePage(slug=slug, title=defaults["title"], content=defaults["content"])
        db.session.add(page)
        db.session.commit()
    return page


@home_bp.route("/")
def index():
    featured_products = (
        Product.query.filter_by(is_active=True, approval_status="approved")
        .order_by(Product.created_at.desc())
        .limit(8)
        .all()
    )
    categories = Category.query.filter_by(is_active=True).all()
    return render_template("index.html", featured_products=featured_products, categories=categories)


@home_bp.route("/about")
def about():
    return render_template("about.html", page=get_or_init_page("about"))


@home_bp.route("/contact")
def contact():
    return render_template("contact.html", page=get_or_init_page("contact"))


@home_bp.route("/privacy")
def privacy():
    return render_template("privacy.html", page=get_or_init_page("privacy"))


@home_bp.route("/terms")
def terms():
    return render_template("terms.html", page=get_or_init_page("terms"))
