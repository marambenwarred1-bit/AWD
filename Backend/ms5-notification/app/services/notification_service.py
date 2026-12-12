"""Core notification processing service with AI pipeline."""

import logging
from datetime import datetime

from app.models.notification import (
    DeliveryAttempt,
    Notification,
    NotificationStatus,
    ProcessedEvent,
)
from app.services.ai.anomaly_detector import AnomalyDetector
from app.services.ai.event_summarizer import EventSummarizer
from app.services.ai.priority_scorer import PriorityScorer

logger = logging.getLogger(__name__)

# Initialize AI components
priority_scorer = PriorityScorer()
event_summarizer = EventSummarizer()
anomaly_detector = AnomalyDetector()


async def process_event(event: dict) -> None:
    """
    Main event processing pipeline:
    1. Idempotency check
    2. AI priority scoring
    3. NLP summarization
    4. Anomaly detection
    5. Notification creation
    6. Dispatch
    """
    event_id = event.get("eventId")
    event_type = event.get("eventType")
    payload = event.get("payload", {})

    # 1. Idempotency — skip already-processed events
    existing = await ProcessedEvent.find_one(ProcessedEvent.event_id == event_id)
    if existing:
        logger.info("Event %s already processed, skipping", event_id)
        return

    # 2. AI Priority Scoring
    priority = priority_scorer.score(event_type, payload)

    # 3. NLP Summarization
    summary = event_summarizer.summarize(event_type, payload)

    # 4. Anomaly Detection
    is_anomalous = anomaly_detector.is_anomalous(event_type, payload)
    if is_anomalous:
        logger.warning("Anomalous event detected: %s [%s]", event_type, event_id)

    # 5. Create notification
    notification = Notification(
        event_id=event_id,
        event_type=event_type,
        title=f"[{priority.value}] {event_type}",
        message=summary,
        priority=priority,
        ai_summary=summary,
        is_anomalous=is_anomalous,
    )
    await notification.insert()

    # 6. Dispatch (email/SMS)
    try:
        from app.providers.email_provider import send_email
        await send_email(notification)
        notification.status = NotificationStatus.SENT
        notification.sent_at = datetime.utcnow()

        await DeliveryAttempt(
            notification_id=str(notification.id),
            channel=notification.channel,
            status="SENT",
        ).insert()
    except Exception as exc:
        logger.exception("Failed to send notification %s", notification.id)
        notification.status = NotificationStatus.FAILED

        await DeliveryAttempt(
            notification_id=str(notification.id),
            channel=notification.channel,
            status="FAILED",
            error_message=str(exc),
        ).insert()

    await notification.save()

    # 7. Mark event as processed
    await ProcessedEvent(
        event_id=event_id,
        event_type=event_type,
        processing_status="SUCCESS" if notification.status == NotificationStatus.SENT else "FAILED",
    ).insert()

    logger.info(
        "Event %s processed → priority=%s anomalous=%s status=%s",
        event_id, priority.value, is_anomalous, notification.status.value,
    )
