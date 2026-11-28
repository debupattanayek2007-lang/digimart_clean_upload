from flask import current_app


class SMSService:
    """SMS alert & OTP dispatcher."""

    @staticmethod
    def send_delivery_otp(mobile: str, order_number: str, otp: str) -> bool:
        current_app.logger.info(
            f"[SMS -> {mobile}] Order {order_number} is out for delivery. Share OTP {otp} with your rider."
        )
        return True
