from database.db import db
from models.user import User
from models.address import Address
from models.wallet import Wallet
from utils.helpers import generate_uid
from utils.validators import is_valid_email, is_valid_mobile, is_valid_pin_code, is_strong_password


class AuthService:
    @staticmethod
    def register_user(data: dict, photo_path: str = "default/avatar.png") -> tuple[bool, str, User | None]:
        full_name = (data.get("full_name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        mobile = (data.get("mobile") or "").strip()
        password = data.get("password") or ""
        street_address = (data.get("address") or "").strip()
        city = (data.get("city") or "Local City").strip()
        state = (data.get("state") or "West Bengal").strip()
        pin_code = (data.get("pin_code") or "").strip()

        if not full_name:
            return False, "Full name is required.", None
        if not is_valid_email(email):
            return False, "Please enter a valid email address.", None
        if not is_valid_mobile(mobile):
            return False, "Please enter a valid 10-digit mobile number.", None
        ok_pass, pass_msg = is_strong_password(password)
        if not ok_pass:
            return False, pass_msg, None
        if not street_address or not is_valid_pin_code(pin_code):
            return False, "Please provide a valid address and 6-digit PIN code.", None

        if User.query.filter_by(email=email).first():
            return False, "An account with this email already exists.", None
        if User.query.filter_by(mobile=mobile).first():
            return False, "An account with this mobile number already exists.", None

        user = User(
            public_uid=generate_uid("USR"),
            full_name=full_name,
            email=email,
            mobile=mobile,
            profile_photo=photo_path or "default/avatar.png",
            is_verified=True,
            active_role="customer",
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        db.session.add(Wallet(user_id=user.id, balance=0.0))
        db.session.add(
            Address(
                user_id=user.id,
                label="Home",
                recipient_name=full_name,
                mobile=mobile,
                street_address=street_address,
                city=city,
                state=state,
                pin_code=pin_code,
                is_default=True,
            )
        )
        db.session.commit()
        return True, f"Welcome {full_name}! Your unique account ID is {user.public_uid}.", user

    @staticmethod
    def authenticate_user(identifier: str, password: str) -> tuple[bool, str, User | None]:
        ident = (identifier or "").strip().lower()
        user = User.query.filter((User.email == ident) | (User.mobile == ident)).first()
        if not user or not user.check_password(password):
            return False, "Invalid email/mobile or password.", None
        if user.is_blocked:
            return False, "Your account has been blocked by the administrator.", None
        return True, "Logged in successfully.", user
