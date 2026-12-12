"""MongoDB document models for notifications (using Beanie ODM)."""

from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field


class NotificationChannel(str, Enum):
    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"


class NotificationStatus(str, Enum):
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"


class NotificationPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class NotificationRecipient(Document):
    """Recipient information embedded or referenced in a notification."""
    user_id: str
    email: Optional[str] = None
    phone: Optional[str] = None

    class Settings:
        name = "notification_recipients"


class DeliveryAttempt(Document):
    """Record of a notification delivery attempt."""
    notification_id: str
    channel: NotificationChannel
    status: str
    attempted_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None

    class Settings:
        name = "delivery_attempts"


class Notification(Document):
    """Core notification document."""
    event_id: str
    event_type: str
    title: str
    message: str
    channel: NotificationChannel = NotificationChannel.EMAIL
    status: NotificationStatus = NotificationStatus.PENDING
    priority: NotificationPriority = NotificationPriority.MEDIUM
    ai_summary: Optional[str] = None
    is_anomalous: bool = False
    recipients: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None

    class Settings:
        name = "notifications"
        indexes = [
            "event_id",
            "event_type",
            "status",
            "created_at",
        ]


class ProcessedEvent(Document):
    """Tracks processed events for idempotency."""
    event_id: str
    event_type: str
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    processing_status: str = "SUCCESS"

    class Settings:
        name = "processed_events"
        indexes = ["event_id"]
