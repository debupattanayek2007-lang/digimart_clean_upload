import re

DISPOSABLE_EMAIL_DOMAINS = {
    "mailinator.com", "tempmail.com", "10minutemail.com", "guerrillamail.com",
    "yopmail.com", "trashmail.com", "fakeinbox.com", "example.com", "test.com",
    "sharklasers.com", "getnada.com", "dispostable.com",
}

DUMMY_MOBILES = {
    "0000000000", "1111111111", "2222222222", "3333333333", "4444444444",
    "5555555555", "6666666666", "7777777777", "8888888888", "9999999999",
    "1234567890", "9876543210", "9999988888", "8888899999",
}


def is_valid_email(email: str) -> bool:
    if not email:
        return False
    cleaned = email.strip().lower()
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, cleaned):
        return False
    domain = cleaned.split("@")[-1]
    return domain not in DISPOSABLE_EMAIL_DOMAINS


def is_valid_mobile(mobile: str) -> bool:
    if not mobile:
        return False
    digits = re.sub(r"\D", "", mobile)
    if digits in DUMMY_MOBILES or len(set(digits)) <= 2:
        return False
    return len(digits) == 10 and digits in {"6", "7", "8", "9"}


def is_valid_pin_code(pin_code: str) -> bool:
    if not pin_code:
        return False
    return bool(re.match(r"^[1-9][0-9]{5}$", str(pin_code).strip()))


def is_valid_upi_id(upi_id: str) -> bool:
    """Verify authentic UPI handle format (e.g., name@okicici, 9830012345@ybl)."""
    if not upi_id:
        return False
    return bool(re.match(r"^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}$", upi_id.strip()))


def is_valid_ifsc(ifsc: str) -> bool:
    """Verify authentic Indian Bank IFSC code format (4 letters + 0 + 6 alphanumeric)."""
    if not ifsc:
        return True  # Optional if UPI is provided
    return bool(re.match(r"^[A-Z]{4}0[A-Z0-9]{6}$", ifsc.strip().upper()))


def is_valid_vehicle_number(vehicle_no: str) -> bool:
    """Verify Indian RTO vehicle registration format (e.g., WB58AD4521 or WB-58-AD-4521)."""
    if not vehicle_no:
        return True  # Bicycles/E-cycles may not have RTO plates
    cleaned = re.sub(r"[\s-]", "", vehicle_no.strip().upper())
    return bool(re.match(r"^[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}$", cleaned))


def is_strong_password(password: str) -> tuple[bool, str]:
    if not password or len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return False, "Password must contain both letters and numbers."
    return True, ""


def validate_real_discount(price: float, discount_percent: float) -> tuple[bool, str]:
    if price <= 0:
        return False, "Product price must be greater than ₹0."
    if discount_percent < 0 or discount_percent > 70:
        return False, "Discount must be authentic and between 0% and 70%."
    return True, ""
