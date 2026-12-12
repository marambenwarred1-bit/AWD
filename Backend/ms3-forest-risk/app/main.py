"""
MS3 — AI-Powered Forest Management & Risk Assessment
FastAPI application entry point.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.forests import router as forests_router
from app.api.routes.zones import router as zones_router
from app.api.routes.environmental import router as env_router
from app.api.routes.risk import router as risk_router
from app.db.mongodb import connect_to_mongo, close_mongo_connection
from app.events.publisher import connect_rabbitmq, close_rabbitmq


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Manage application startup and shutdown."""
    await connect_to_mongo()
    await connect_rabbitmq()
    yield
    await close_rabbitmq()
    await close_mongo_connection()


app = FastAPI(
    title="MS3 — AI Forest Management & Risk Assessment",
    description=(
        "Manages forests, zones and vegetation data. "
        "Uses AI/ML models (scikit-learn, Transformers) for fire risk "
        "prediction, environmental pattern analysis and spatial risk mapping."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

app.include_router(forests_router, prefix="/api/forests", tags=["Forests"])
app.include_router(zones_router, prefix="/api/zones", tags=["Zones"])
app.include_router(env_router, prefix="/api/environmental-data", tags=["Environmental Data"])
app.include_router(risk_router, prefix="/api/risk-assessments", tags=["Risk Assessments"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ms3-forest-risk"}
