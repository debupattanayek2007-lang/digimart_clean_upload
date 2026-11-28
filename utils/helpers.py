import re
import uuid
import random
from datetime import datetime


def generate_uid(prefix: str) -> str:
    """Generate a readable, collision-resistant unique identifier (e.g., USR-8F3A91)."""
    token = uuid.uuid4().hex[:6].upper()
    return f"{prefix}-{token}"


def generate_otp(length: int = 4) -> str:
    """Generate a numeric OTP for verification and delivery handover."""
    start = 10 ** (length - 1)
    end = (10**length) - 1
    return str(random.randint(start, end))


def slugify_text(text: str) -> str:
    """Convert product or category names into clean URL-safe slugs."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    text = re.sub(r"^-+|-+$", "", text)
    return f"{text}-{uuid.uuid4().hex[:4]}"


def format_datetime(dt: datetime) -> str:
    if not dt:
        return "N/A"
    return dt.strftime("%d %b %Y, %I:%M %p")


def parse_pin_codes(raw_pins: str) -> list:
    if not raw_pins:
        return ["ALL"]
    cleaned = [p.strip().upper() for p in raw_pins.split(",") if p.strip()]
    return cleaned if cleaned else ["ALL"]
