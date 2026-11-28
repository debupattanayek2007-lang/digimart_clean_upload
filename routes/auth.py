import time
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, current_user, login_required
from services.auth_service import AuthService
from services.user_service import UserService
from integrations.email_service import EmailService
from utils.image_handler import save_uploaded_image
from utils.helpers import generate_otp
from utils.validators import is_valid_email, is_valid_mobile, is_valid_pin_code, is_strong_password
from utils.security import generate_reset_token, verify_reset_token
from models.user import User
from database.db import db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard"))

    if request.method == "POST":
        identifier = request.form.get("identifier")
        password = request.form.get("password")
        ok, msg, user = AuthService.authenticate_user(identifier, password)
        if ok:
            login_user(user, remember=True)
            flash(msg, "success")
            if user.is_admin:
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("customer.dashboard"))
        flash(msg, "danger")

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard"))

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        mobile = (request.form.get("mobile") or "").strip()
        password = request.form.get("password") or ""
        address = (request.form.get("address") or "").strip()
        city = (request.form.get("city") or "").strip()
        state = (request.form.get("state") or "").strip()
        pin_code = (request.form.get("pin_code") or "").strip()

        if not full_name or not is_valid_email(email) or not is_valid_mobile(mobile):
            flash("Please enter a genuine name, real email address, and valid 10-digit mobile number.", "danger")
            return render_template("auth/register.html")

        ok_pass, pass_msg = is_strong_password(password)
        if not ok_pass:
            flash(pass_msg, "danger")
            return render_template("auth/register.html")

        if not address or not is_valid_pin_code(pin_code):
            flash("Please provide a complete address and valid 6-digit PIN code.", "danger")
            return render_template("auth/register.html")

        if User.query.filter((User.email == email) | (User.mobile == mobile)).first():
            flash("An account with this email or mobile number already exists.", "danger")
            return render_template("auth/register.html")

        photo_file = request.files.get("profile_photo")
        saved_photo = save_uploaded_image(photo_file, subfolder="profiles") or "default/avatar.png"

        otp_code = generate_otp(6)
        sent, mail_msg = EmailService.send_registration_otp(email, full_name, otp_code)
        if not sent:
            flash(mail_msg, "danger")
            return render_template("auth/register.html")

        session["pending_registration"] = {
            "data": {
                "full_name": full_name,
                "email": email,
                "mobile": mobile,
                "password": password,
                "address": address,
                "city": city,
                "state": state,
                "pin_code": pin_code,
            },
            "photo_path": saved_photo,
            "otp": otp_code,
            "expires_at": time.time() + 600,
        }
        flash(f"A 6-digit verification OTP has been sent to {email}.", "info")
        return redirect(url_for("auth.verify_account"))

    return render_template("auth/register.html")


@auth_bp.route("/verify-account", methods=["GET", "POST"])
def verify_account():
    pending = session.get("pending_registration")
    if not pending:
        flash("No pending registration found. Please register first.", "warning")
        return redirect(url_for("auth.register"))

    if request.method == "POST":
        entered_otp = (request.form.get("otp") or "").strip()
        if time.time() > pending["expires_at"]:
            session.pop("pending_registration", None)
            flash("OTP expired. Please register again.", "danger")
            return redirect(url_for("auth.register"))

        if entered_otp != pending["otp"]:
            flash("Incorrect OTP. Check your email inbox and try again.", "danger")
            return render_template("auth/verify_account.html", email=pending["data"]["email"])

        ok, msg, user = AuthService.register_user(pending["data"], photo_path=pending["photo_path"])
        session.pop("pending_registration", None)
        if ok:
            login_user(user, remember=True)
            flash(msg, "success")
            return redirect(url_for("customer.dashboard"))
        flash(msg, "danger")

    return render_template("auth/verify_account.html", email=pending["data"]["email"])


@auth_bp.route("/switch-role/<string:role>")
@login_required
def switch_role(role):
    ok, msg = UserService.switch_active_role(current_user, role)
    flash(msg, "success" if ok else "warning")
    if role == "seller":
        return redirect(url_for("seller.dashboard"))
    if role == "delivery":
        return redirect(url_for("delivery.dashboard"))
    if role == "admin":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("customer.dashboard"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user:
            token = generate_reset_token(email)
            reset_link = url_for("auth.reset_password", token=token, _external=True)
            EmailService.send_email(email, "Digital Market Password Reset", f"Reset your password here: {reset_link}")
        flash("If that email is registered, a password reset link has been sent to your inbox.", "info")
    return render_template("auth/forgot_password.html")


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    email = verify_reset_token(token)
    if not email:
        flash("Reset link is invalid or expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":
        new_pass = request.form.get("password")
        ok_p, msg_p = is_strong_password(new_pass)
        user = User.query.filter_by(email=email).first()
        if user and ok_p:
            user.set_password(new_pass)
            db.session.commit()
            flash("Password updated! Please log in.", "success")
            return redirect(url_for("auth.login"))
        flash(msg_p or "Invalid password.", "danger")

    return render_template("auth/reset_password.html", token=token)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("home.index"))
