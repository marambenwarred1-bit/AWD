"""Email provider using async SMTP."""

import logging

import aiosmtplib
from email.message import EmailMessage

from app.core.config import settings
from app.models.notification import Notification

logger = logging.getLogger(__name__)


async def send_email(notification: Notification) -> None:
    """Send an email notification."""
    msg = EmailMessage()
    msg["Subject"] = notification.title
    msg["From"] = f"Forest Fire Management <noreply@{settings.smtp_host}>"
    msg["To"] = ", ".join(notification.recipients) if notification.recipients else "admin@forest-fire.local"
    msg.set_content(notification.message)

    await aiosmtplib.send(
        msg,
        hostname=settings.smtp_host,
        port=settings.smtp_port,
        username=settings.smtp_user or None,
        password=settings.smtp_password or None,
        start_tls=True,
    )

    logger.info("Email sent for notification %s", notification.id)
