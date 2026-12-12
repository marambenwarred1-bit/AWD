"""MongoDB document models for forests, zones and environmental data."""

from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Forest(Document):
    """Forest document."""
    name: str
    region: str
    area: float
    forest_type: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "forests"


class ForestZone(Document):
    """Zone within a forest."""
    forest_id: str
    name: str
    latitude: float
    longitude: float
    area: float
    risk_category: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "forest_zones"
        indexes = ["forest_id"]


class Vegetation(Document):
    """Vegetation data for a zone."""
    zone_id: str
    vegetation_type: str
    density: float  # 0.0 to 1.0
    flammability: Optional[str] = None
    description: Optional[str] = None

    class Settings:
        name = "vegetation"
        indexes = ["zone_id"]


class EnvironmentalData(Document):
    """Environmental observation for a zone."""
    zone_id: str
    temperature: float
    humidity: float
    wind_speed: float
    precipitation: float = 0.0
    source: str = "MANUAL"
    recorded_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "environmental_data"
        indexes = ["zone_id", "recorded_at"]


class RiskAssessment(Document):
    """AI-generated risk assessment for a zone."""
    zone_id: str
    risk_score: float
    risk_level: RiskLevel
    formula_version: str = "v2.0-ai"
    # AI enrichment fields
    fwi_index: Optional[float] = None
    fwi_danger_class: Optional[str] = None
    environmental_alerts: list[str] = Field(default_factory=list)
    is_anomalous: bool = False
    drought_index: float = 0.0
    prediction_confidence: Optional[float] = None
    assessed_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "risk_assessments"
        indexes = ["zone_id", "assessed_at", "risk_level"]
