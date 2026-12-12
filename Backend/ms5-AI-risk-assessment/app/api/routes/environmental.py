"""REST API routes for environmental data with AI analysis."""

from fastapi import APIRouter, HTTPException

from app.models.forest import EnvironmentalData, ForestZone
from app.services.ai.environmental_analyzer import EnvironmentalAnalyzer

router = APIRouter()
analyzer = EnvironmentalAnalyzer()


@router.post("/", status_code=201)
async def record_environmental_data(data: dict):
    """
    Record an environmental observation.
    Returns the saved data along with AI-generated analysis.
    """
    zone_id = data.get("zone_id")
    zone = await ForestZone.get(zone_id) if zone_id else None
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    env_data = EnvironmentalData(**data)
    await env_data.insert()

    # AI analysis
    analysis = analyzer.analyze(
        zone_id=zone_id,
        temperature=data.get("temperature", 0),
        humidity=data.get("humidity", 50),
        wind_speed=data.get("wind_speed", 0),
    )

    return {"data": env_data, "ai_analysis": analysis}


@router.get("/zones/{zone_id}/stats")
async def get_zone_env_stats(zone_id: str):
    """Get AI-computed environmental statistics for a zone."""
    return analyzer.get_zone_stats(zone_id)
