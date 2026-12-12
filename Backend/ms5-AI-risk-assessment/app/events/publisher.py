"""RabbitMQ event publisher for MS3."""

import json
import logging
import uuid
from datetime import datetime

import aio_pika

from app.core.config import settings

logger = logging.getLogger(__name__)

_connection = None
_channel = None
_exchange = None


async def connect_rabbitmq():
    """Connect to RabbitMQ and declare the exchange."""
    global _connection, _channel, _exchange
    _connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    _channel = await _connection.channel()
    _exchange = await _channel.declare_exchange(
        settings.rabbitmq_exchange, aio_pika.ExchangeType.TOPIC, durable=True,
    )
    logger.info("RabbitMQ publisher connected — exchange: %s", settings.rabbitmq_exchange)


async def publish_event(event_type: str, routing_key: str, payload: dict) -> str:
    """Publish a domain event to RabbitMQ."""
    event_id = str(uuid.uuid4())
    event = {
        "eventId": event_id,
        "eventType": event_type,
        "eventVersion": 1,
        "occurredAt": datetime.utcnow().isoformat() + "Z",
        "producer": "ms3-forest-risk",
        "correlationId": event_id,
        "payload": payload,
    }

    if _exchange is None:
        logger.error("RabbitMQ not connected — event %s dropped", event_type)
        return event_id

    message = aio_pika.Message(
        body=json.dumps(event).encode(),
        content_type="application/json",
        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
    )
    await _exchange.publish(message, routing_key=routing_key)
    logger.info("Published %s [%s] → %s", event_type, event_id, routing_key)
    return event_id


async def publish_high_risk_detected(zone_id: str, risk_score: float, risk_level: str) -> str:
    """Publish HIGH_RISK_DETECTED event."""
    return await publish_event(
        event_type="HIGH_RISK_DETECTED",
        routing_key="risk.high",
        payload={
            "forestZoneId": zone_id,
            "riskScore": risk_score,
            "riskLevel": risk_level,
        },
    )


async def close_rabbitmq():
    """Close RabbitMQ connection."""
    global _connection
    if _connection:
        await _connection.close()
        logger.info("RabbitMQ connection closed")
