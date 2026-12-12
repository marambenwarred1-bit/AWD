"""REST API routes for AI-powered risk assessment."""

from fastapi import APIRouter, HTTPException, Query

from app.core.config import settings
from app.events.publisher import publish_high_risk_detected
from app.models.forest import (
    EnvironmentalData,
    ForestZone,
    RiskAssessment,
    Vegetation,
)
from app.services.ai.environmental_analyzer import EnvironmentalAnalyzer
from app.services.ai.fire_weather_index import FireWeatherIndex
from app.services.ai.risk_predictor import RiskPredictor

router = APIRouter()

risk_predictor = RiskPredictor(model_path=settings.risk_model_path)
env_analyzer = EnvironmentalAnalyzer()
fwi_calculator = FireWeatherIndex()


@router.post("/zones/{zone_id}", status_code=201)
async def calculate_risk(zone_id: str):
    """
    AI-powered risk assessment for a zone.

    Pipeline:
    1. Retrieve latest environmental data
    2. Retrieve vegetation characteristics
    3. ML risk prediction (or algorithmic fallback)
    4. Fire Weather Index calculation
    5. Environmental anomaly analysis
    6. Publish HIGH_RISK_DETECTED if threshold reached
    """
    zone = await ForestZone.get(zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    # Latest environmental data
    env = await EnvironmentalData.find(
        EnvironmentalData.zone_id == zone_id
    ).sort("-recorded_at").first_or_none()

    if not env:
        raise HTTPException(status_code=400, detail="No environmental data available for this zone")

    # Vegetation data
    veg = await Vegetation.find(Vegetation.zone_id == zone_id).first_or_none()
    veg_type = veg.vegetation_type if veg else "mixed"
    veg_density = veg.density if veg else 0.5

    # 1. ML Risk Prediction
    risk_score, risk_level = risk_predictor.predict(
        temperature=env.temperature,
        humidity=env.humidity,
        wind_speed=env.wind_speed,
        vegetation_type=veg_type,
        vegetation_density=veg_density,
        recent_rainfall_mm=env.precipitation,
    )

    # 2. Fire Weather Index
    fwi_result = fwi_calculator.calculate(
        temperature=env.temperature,
        humidity=env.humidity,
        wind_speed=env.wind_speed,
        precipitation=env.precipitation,
    )

    # 3. Environmental anomaly analysis
    env_analysis = env_analyzer.analyze(
        zone_id=zone_id,
        temperature=env.temperature,
        humidity=env.humidity,
        wind_speed=env.wind_speed,
    )

    # Persist assessment
    assessment = RiskAssessment(
        zone_id=zone_id,
        risk_score=risk_score,
        risk_level=risk_level,
        fwi_index=fwi_result["fwi"],
        fwi_danger_class=fwi_result["danger_class"],
        environmental_alerts=env_analysis.get("alerts", []),
        is_anomalous=env_analysis.get("is_anomalous", False),
        drought_index=env_analysis.get("drought_index", 0),
    )
    await assessment.insert()

    # Update zone risk category
    await zone.update({"$set": {"risk_category": risk_level.value}})

    # Publish event if HIGH or CRITICAL
    if risk_level.value in ("HIGH", "CRITICAL"):
        await publish_high_risk_detected(zone_id, risk_score, risk_level.value)

    return {
        "assessment": assessment,
        "fwi": fwi_result,
        "environmental_analysis": env_analysis,
    }


@router.get("/zones/{zone_id}")
async def get_risk_history(
    zone_id: str,
    limit: int = Query(default=20, le=100),
):
    """Get risk assessment history for a zone."""
    assessments = (
        await RiskAssessment.find(RiskAssessment.zone_id == zone_id)
        .sort("-assessed_at")
        .limit(limit)
        .to_list()
    )
    return {"data": assessments, "total": len(assessments)}
