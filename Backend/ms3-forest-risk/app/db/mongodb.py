"""MongoDB connection manager for MS3."""

import logging

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings
from app.models.forest import (
    EnvironmentalData,
    Forest,
    ForestZone,
    RiskAssessment,
    Vegetation,
)

logger = logging.getLogger(__name__)

_client: AsyncIOMotorClient | None = None


async def connect_to_mongo():
    """Initialize MongoDB connection and Beanie ODM."""
    global _client
    _client = AsyncIOMotorClient(settings.mongodb_url)
    await init_beanie(
        database=_client[settings.mongodb_db_name],
        document_models=[Forest, ForestZone, Vegetation, EnvironmentalData, RiskAssessment],
    )
    logger.info("Connected to MongoDB: %s", settings.mongodb_db_name)


async def close_mongo_connection():
    global _client
    if _client:
        _client.close()
        logger.info("MongoDB connection closed")
