"""
MS5 — AI-Powered Notification & Event Management
FastAPI application entry point.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.notifications import router as notifications_router
from app.consumers.rabbitmq_consumer import start_rabbitmq_consumer, stop_rabbitmq_consumer
from app.db.mongodb import connect_to_mongo, close_mongo_connection


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Manage application startup and shutdown events."""
    # Startup
    await connect_to_mongo()
    await start_rabbitmq_consumer()
    yield
    # Shutdown
    await stop_rabbitmq_consumer()
    await close_mongo_connection()


app = FastAPI(
    title="MS5 — AI-Powered Notification Service",
    description=(
        "Consumes domain events from MS1–MS4 via RabbitMQ, "
        "applies AI-driven priority scoring, NLP summarization, "
        "and anomaly detection, then dispatches notifications."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(notifications_router, prefix="/api/notifications", tags=["Notifications"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ms5-notification"}
