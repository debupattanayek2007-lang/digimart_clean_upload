from database.db import db
from models.user import User
from models.address import Address
from models.seller import Seller
from models.delivery_partner import DeliveryPartner
from utils.helpers import generate_uid
from utils.validators import (
    is_valid_pin_code,
    is_valid_mobile,
    is_valid_upi_id,
    is_valid_ifsc,
    is_valid_vehicle_number,
)


class UserService:
    @staticmethod
    def switch_active_role(user: User, target_role: str) -> tuple[bool, str]:
        if target_role not in user.available_roles:
            return False, "You have not activated that role yet."
        user.active_role = target_role
        db.session.commit()
        return True, f"Switched dashboard view to {target_role.title()}."

    @staticmethod
    def add_address(user_id: int, form_data: dict) -> tuple[bool, str]:
        pin = (form_data.get("pin_code") or "").strip()
        mobile = (form_data.get("mobile") or "").strip()
        street = (form_data.get("street_address") or "").strip()
        if len(street) < 8:
            return False, "Please enter a complete street/house address."
        if not is_valid_pin_code(pin):
            return False, "Invalid 6-digit Indian PIN code."
        if not is_valid_mobile(mobile):
            return False, "Invalid 10-digit mobile number."

        is_default = bool(form_data.get("is_default"))
        if is_default:
            Address.query.filter_by(user_id=user_id, is_default=True).update({"is_default": False})

        addr = Address(
            user_id=user_id,
            label=(form_data.get("label") or "Home").strip(),
            recipient_name=(form_data.get("recipient_name") or "").strip(),
            mobile=mobile,
            street_address=street,
            city=(form_data.get("city") or "").strip(),
            state=(form_data.get("state") or "").strip(),
            pin_code=pin,
            is_default=is_default or (Address.query.filter_by(user_id=user_id).count() == 0),
        )
        db.session.add(addr)
        db.session.commit()
        return True, "Address saved successfully."

    @staticmethod
    def register_seller_role(user: User, form_data: dict, doc_path: str = None) -> tuple[bool, str]:
        if user.seller_profile:
            return False, "Seller profile is already registered under your account."

        shop_name = (form_data.get("shop_name") or "").strip()
        pickup_addr = (form_data.get("pickup_address") or "").strip()
        pickup_pin = (form_data.get("pickup_pin_code") or "").strip()
        contact_no = (form_data.get("contact_number") or user.mobile).strip()
        upi_id = (form_data.get("upi_id") or "").strip()
        ifsc = (form_data.get("ifsc_code") or "").strip().upper()

        if len(shop_name) < 3 or len(pickup_addr) < 8:
            return False, "Please provide a genuine shop name and full pickup address."
        if not is_valid_pin_code(pickup_pin):
            return False, "Enter a valid 6-digit pickup PIN code."
        if not is_valid_mobile(contact_no):
            return False, "Enter a valid 10-digit business contact number."
        if not is_valid_upi_id(upi_id):
            return False, "Enter a valid UPI ID (e.g., yourname@okicici or mobile@ybl)."
        if ifsc and not is_valid_ifsc(ifsc):
            return False, "Invalid Bank IFSC code format (e.g., SBIN0001234)."
        if not doc_path:
            return False, "Mandatory KYC verification document (GST / Trade Licence / Govt ID) is required."

        seller = Seller(
            user_id=user.id,
            seller_code=generate_uid("SEL"),
            seller_name=(form_data.get("seller_name") or user.full_name).strip(),
            shop_name=shop_name,
            shop_description=(form_data.get("shop_description") or "").strip(),
            contact_number=contact_no,
            pickup_address=pickup_addr,
            pickup_pin_code=pickup_pin,
            business_category=(form_data.get("business_category") or "General").strip(),
            bank_account_name=(form_data.get("bank_account_name") or "").strip(),
            bank_account_number=(form_data.get("bank_account_number") or "").strip(),
            ifsc_code=ifsc,
            upi_id=upi_id,
            document_path=doc_path,
            approval_status="pending",
        )
        db.session.add(seller)
        db.session.commit()
        return True, "Seller KYC submitted! Awaiting Admin document verification."

    @staticmethod
    def register_delivery_role(user: User, form_data: dict, doc_path: str = None) -> tuple[bool, str]:
        if user.delivery_profile:
            return False, "Delivery Partner profile is already linked to your account."

        vehicle_type = (form_data.get("vehicle_type") or "").strip()
        vehicle_no = (form_data.get("vehicle_number") or "").strip().upper()
        license_no = (form_data.get("driving_license_no") or "").strip().upper()
        upi_id = (form_data.get("upi_id") or "").strip()

        if "Bicycle" not in vehicle_type and not is_valid_vehicle_number(vehicle_no):
            return False, "Enter a valid RTO vehicle number (e.g., WB-58-AD-4521)."
        if len(license_no) < 6:
            return False, "Enter a valid Driving Licence or Government ID number."
        if not is_valid_upi_id(upi_id):
            return False, "Enter a valid UPI ID for delivery payouts."
        if not doc_path:
            return False, "Mandatory Driving Licence / Identity document upload is required."

        partner = DeliveryPartner(
            user_id=user.id,
            partner_code=generate_uid("DEL"),
            vehicle_type=vehicle_type,
            vehicle_number=vehicle_no,
            driving_license_no=license_no,
            identity_doc_path=doc_path,
            service_pin_codes=(form_data.get("service_pin_codes") or "ALL").strip(),
            bank_details=(form_data.get("bank_details") or "").strip(),
            upi_id=upi_id,
            approval_status="pending",
            is_online=False,
        )
        db.session.add(partner)
        db.session.commit()
        return True, "Delivery Partner KYC submitted! Awaiting Admin verification."
