"""MongoDB connection manager using Motor + Beanie."""

import logging

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings
from app.models.notification import (
    DeliveryAttempt,
    Notification,
    NotificationRecipient,
    ProcessedEvent,
)

logger = logging.getLogger(__name__)

_client: AsyncIOMotorClient | None = None


async def connect_to_mongo():
    """Initialize MongoDB connection and Beanie ODM."""
    global _client
    _client = AsyncIOMotorClient(settings.mongodb_url)
    await init_beanie(
        database=_client[settings.mongodb_db_name],
        document_models=[
            Notification,
            NotificationRecipient,
            DeliveryAttempt,
            ProcessedEvent,
        ],
    )
    logger.info("Connected to MongoDB: %s", settings.mongodb_db_name)


async def close_mongo_connection():
    """Close MongoDB connection."""
    global _client
    if _client:
        _client.close()
        logger.info("MongoDB connection closed")
