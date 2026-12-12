"""
RabbitMQ event consumer for MS5.

Listens to domain events from MS1–MS4 and processes them
through the AI pipeline before dispatching notifications.
"""

import json
import logging

import aio_pika

from app.core.config import settings

logger = logging.getLogger(__name__)

_connection = None
_channel = None


async def start_rabbitmq_consumer():
    """Connect to RabbitMQ and begin consuming events."""
    global _connection, _channel

    _connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    _channel = await _connection.channel()
    await _channel.set_qos(prefetch_count=10)

    exchange = await _channel.declare_exchange(
        settings.rabbitmq_exchange, aio_pika.ExchangeType.TOPIC, durable=True
    )

    # Declare queues and bind routing keys
    queue_bindings = {
        "notification.fire": ["fire.reported", "fire.status.changed"],
        "notification.volunteer": ["volunteer.assigned", "intervention.completed"],
        "notification.risk": ["risk.high"],
        "notification.equipment": ["resource.assigned", "maintenance.overdue"],
    }

    for queue_name, routing_keys in queue_bindings.items():
        queue = await _channel.declare_queue(queue_name, durable=True)
        for key in routing_keys:
            await queue.bind(exchange, routing_key=key)
        await queue.consume(_on_message)

    logger.info("RabbitMQ consumer started — listening on %d queues", len(queue_bindings))


async def _on_message(message: aio_pika.IncomingMessage):
    """Process an incoming domain event."""
    async with message.process():
        try:
            body = json.loads(message.body.decode())
            event_id = body.get("eventId")
            event_type = body.get("eventType")

            logger.info("Received event %s [%s]", event_type, event_id)

            # Delegate to notification service
            from app.services.notification_service import process_event
            await process_event(body)

        except Exception:
            logger.exception("Failed to process message")
            # Message will be nacked and sent to DLQ after retries


async def stop_rabbitmq_consumer():
    """Gracefully close the RabbitMQ connection."""
    global _connection
    if _connection:
        await _connection.close()
        logger.info("RabbitMQ connection closed")
