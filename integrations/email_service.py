import smtplib
from email.message import EmailMessage
from flask import current_app


class EmailService:
    """Real SMTP email sender for account verification OTPs and order alerts."""

    @staticmethod
    def send_email(to_email: str, subject: str, body: str) -> tuple[bool, str]:
        smtp_server = current_app.config.get("SMTP_SERVER", "://gmail.com")
        smtp_port = int(current_app.config.get("SMTP_PORT", 587))
        smtp_user = (current_app.config.get("SMTP_USER") or "").strip()
        smtp_password = (current_app.config.get("SMTP_PASSWORD") or "").strip()

        if not smtp_user or not smtp_password or "your-app-password" in smtp_password:
            current_app.logger.warning(f"[SMTP NOT CONFIGURED] To: {to_email} | {subject} | {body}")
            return False, "SMTP credentials not configured in .env file."

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = f"Digital Market <{smtp_user}>"
        msg["To"] = to_email
        msg.set_content(body)

        try:
            with smtplib.SMTP(smtp_server, smtp_port, timeout=15) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
            return True, "Verification email sent."
        except Exception as exc:
            current_app.logger.error(f"Email delivery failed to {to_email}: {exc}")
            return False, "Could not send verification email. Check your email address or SMTP settings."

    @staticmethod
    def send_registration_otp(to_email: str, full_name: str, otp: str) -> tuple[bool, str]:
        subject = f"{otp} is your Digital Market verification code"
        body = (
            f"Hello {full_name},\n\n"
            f"Your 6-digit Digital Market verification OTP is: {otp}\n\n"
            f"This code expires in 10 minutes. Do not share it with anyone.\n\n"
            f"— Digital Market Security Team"
        )
        return EmailService.send_email(to_email, subject, body)
