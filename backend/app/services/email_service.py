import logging
import smtplib
from email.message import EmailMessage
from typing import Optional

from app.core.config import get_settings

logger = logging.getLogger("sais.email")


def send_password_reset_email(recipient_email: str, reset_token: str) -> dict[str, Optional[str]]:
    """
    Send a password reset link via SMTP when configured.

    In local development without SMTP credentials, returns explicit status metadata
    so the caller knows SMTP is not configured rather than pretending mail was sent.
    """
    settings = get_settings()
    reset_url = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?token={reset_token}"

    if not settings.SMTP_HOST or not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.info(
            "SMTP not configured (APP_ENV=%s). Password reset URL for %s: %s",
            settings.APP_ENV,
            recipient_email,
            reset_url,
        )
        return {
            "delivery_mode": "development_console",
            "dev_token": reset_token if settings.APP_ENV == "development" else None,
        }

    msg = EmailMessage()
    msg["Subject"] = "SAIS — Password Reset Request"
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = recipient_email
    msg.set_content(
        f"Hello,\n\n"
        f"We received a request to reset your password for SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS).\n"
        f"Use the link below within {settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} minutes:\n\n"
        f"{reset_url}\n\n"
        f"If you did not request this, you can safely ignore this email.\n"
    )

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
        server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)

    return {"delivery_mode": "smtp", "dev_token": None}
