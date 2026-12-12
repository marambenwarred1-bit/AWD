"""SMS provider (pluggable — Twilio, Vonage, etc.)."""

import logging

import httpx

from app.core.config import settings
from app.models.notification import Notification

logger = logging.getLogger(__name__)


async def send_sms(notification: Notification) -> None:
    """Send an SMS notification via configured provider."""
    # Placeholder — replace with real Twilio / Vonage integration
    logger.info(
        "SMS dispatch [simulated] for notification %s — message: %s",
        notification.id,
        notification.message[:80],
    )
