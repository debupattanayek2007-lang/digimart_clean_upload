import base64
import hashlib
import hmac
import json
import urllib.request
import urllib.error
import uuid
from flask import current_app


class PaymentGateway:
    """Real Razorpay Payment Gateway integration (UPI, Cards, NetBanking) with HMAC signature verification."""

    @staticmethod
    def is_live_configured() -> bool:
        key_id = (current_app.config.get("PAYMENT_GATEWAY_KEY") or "").strip()
        key_secret = (current_app.config.get("PAYMENT_GATEWAY_SECRET") or "").strip()
        return key_id.startswith("rzp_") and len(key_secret) > 10 and "your_key" not in key_id

    @staticmethod
    def create_payment_order(amount: float, currency: str = "INR", receipt: str = "") -> dict:
        key_id = (current_app.config.get("PAYMENT_GATEWAY_KEY") or "").strip()
        key_secret = (current_app.config.get("PAYMENT_GATEWAY_SECRET") or "").strip()
        amount_paise = int(round(float(amount) * 100))

        # Call real Razorpay Orders API when keys are configured in .env
        if PaymentGateway.is_live_configured():
            url = "https://razorpay.com"
            payload = json.dumps(
                {
                    "amount": amount_paise,
                    "currency": currency,
                    "receipt": receipt or f"rcpt_{uuid.uuid4().hex[:10]}",
                    "payment_capture": 1,
                }
            ).encode("utf-8")

            auth_token = base64.b64encode(f"{key_id}:{key_secret}".encode("utf-8")).decode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Basic {auth_token}",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    rzp_order = json.loads(resp.read().decode("utf-8"))
                    return {
                        "mode": "razorpay",
                        "gateway_order_id": rzp_order["id"],
                        "amount": round(amount, 2),
                        "amount_paise": amount_paise,
                        "currency": currency,
                        "key_id": key_id,
                        "status": "created",
                    }
            except urllib.error.URLError as exc:
                current_app.logger.error(f"Razorpay order creation failed: {exc}")
                raise RuntimeError("Unable to reach Razorpay payment server. Check your API keys.")

        # Fallback sandbox mode when Razorpay keys are not yet entered in .env
        return {
            "mode": "sandbox",
            "gateway_order_id": f"order_sandbox_{uuid.uuid4().hex[:12]}",
            "amount": round(amount, 2),
            "amount_paise": amount_paise,
            "currency": currency,
            "key_id": "rzp_test_sandbox",
            "status": "created",
        }

    @staticmethod
    def verify_razorpay_signature(razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> bool:
        """Cryptographically verify payment authenticity using Razorpay Key Secret."""
        key_secret = (current_app.config.get("PAYMENT_GATEWAY_SECRET") or "").strip()
        if not razorpay_order_id or not razorpay_payment_id or not razorpay_signature:
            return False
        message = f"{razorpay_order_id}|{razorpay_payment_id}".encode("utf-8")
        generated = hmac.new(key_secret.encode("utf-8"), message, hashlib.sha256).hexdigest()
        return hmac.compare_digest(generated, razorpay_signature)

    @staticmethod
    def verify_payment(
        gateway_order_id: str,
        method: str,
        razorpay_payment_id: str = "",
        razorpay_signature: str = "",
    ) -> dict:
        if PaymentGateway.is_live_configured():
            is_valid = PaymentGateway.verify_razorpay_signature(
                gateway_order_id, razorpay_payment_id, razorpay_signature
            )
            if not is_valid:
                return {"verified": False, "gateway_ref": "", "status": "failed"}
            return {
                "verified": True,
                "gateway_ref": razorpay_payment_id,
                "method": method,
                "status": "success",
            }

        return {
            "verified": True,
            "gateway_ref": f"pay_sandbox_{uuid.uuid4().hex[:14].upper()}",
            "method": method,
            "status": "success",
        }
