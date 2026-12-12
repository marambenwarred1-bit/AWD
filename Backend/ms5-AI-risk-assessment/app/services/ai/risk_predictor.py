"""
AI-powered fire risk prediction.

Uses a trained ML classifier to predict risk level based on:
- Environmental factors (temperature, humidity, wind speed)
- Vegetation characteristics (type, density, flammability)
- Historical fire data for the zone
- Seasonal patterns
"""

import logging
from enum import Enum

import numpy as np

logger = logging.getLogger(__name__)


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# Feature weights for rule-based fallback
VEGETATION_FLAMMABILITY = {
    "coniferous": 0.9,
    "deciduous": 0.5,
    "mixed": 0.7,
    "shrubland": 0.85,
    "grassland": 0.6,
}


class RiskPredictor:
    """Predict fire risk using ML model with algorithmic fallback."""

    def __init__(self, model_path: str | None = None):
        self.model = None
        if model_path:
            try:
                import joblib
                self.model = joblib.load(model_path)
                logger.info("Risk prediction ML model loaded from %s", model_path)
            except Exception:
                logger.warning("ML model not available at %s, using algorithmic scoring", model_path)

    def predict(
        self,
        temperature: float,
        humidity: float,
        wind_speed: float,
        vegetation_type: str = "mixed",
        vegetation_density: float = 0.5,
        recent_rainfall_mm: float = 10.0,
    ) -> tuple[float, RiskLevel]:
        """
        Predict fire risk score and level.

        Returns:
            (risk_score: 0-100, risk_level: RiskLevel)
        """
        if self.model is not None:
            return self._ml_predict(
                temperature, humidity, wind_speed,
                vegetation_type, vegetation_density, recent_rainfall_mm,
            )
        return self._algorithmic_predict(
            temperature, humidity, wind_speed,
            vegetation_type, vegetation_density, recent_rainfall_mm,
        )

    def _ml_predict(self, temperature, humidity, wind_speed,
                    vegetation_type, vegetation_density, recent_rainfall_mm) -> tuple[float, RiskLevel]:
        """Use trained ML model for prediction."""
        features = self._extract_features(
            temperature, humidity, wind_speed,
            vegetation_type, vegetation_density, recent_rainfall_mm,
        )
        risk_score = float(self.model.predict(np.array([features]))[0])
        risk_score = max(0.0, min(100.0, risk_score))
        return risk_score, self._score_to_level(risk_score)

    def _algorithmic_predict(self, temperature, humidity, wind_speed,
                             vegetation_type, vegetation_density, recent_rainfall_mm) -> tuple[float, RiskLevel]:
        """
        Documented algorithmic risk calculation (fallback / baseline).

        Formula:
            riskScore = (tempFactor × 0.30) + (humidityFactor × 0.25)
                      + (windFactor × 0.20) + (vegetationFactor × 0.15)
                      + (rainfallFactor × 0.10)

        Each factor is normalized to 0-100 before weighting.
        """
        # Temperature factor: higher temp = higher risk (0°C=0, 45°C=100)
        temp_factor = min(100.0, max(0.0, (temperature / 45.0) * 100.0))

        # Humidity factor: lower humidity = higher risk (inverted)
        humidity_factor = min(100.0, max(0.0, (1.0 - humidity / 100.0) * 100.0))

        # Wind factor: higher wind = higher risk (0 km/h=0, 80 km/h=100)
        wind_factor = min(100.0, max(0.0, (wind_speed / 80.0) * 100.0))

        # Vegetation factor: flammability × density
        flammability = VEGETATION_FLAMMABILITY.get(vegetation_type.lower(), 0.5)
        vegetation_factor = flammability * vegetation_density * 100.0

        # Rainfall factor: less rain = higher risk (inverted, 0mm=100, 50mm+=0)
        rainfall_factor = min(100.0, max(0.0, (1.0 - recent_rainfall_mm / 50.0) * 100.0))

        # Weighted sum
        risk_score = (
            temp_factor * 0.30
            + humidity_factor * 0.25
            + wind_factor * 0.20
            + vegetation_factor * 0.15
            + rainfall_factor * 0.10
        )

        risk_score = max(0.0, min(100.0, risk_score))
        return round(risk_score, 2), self._score_to_level(risk_score)

    @staticmethod
    def _score_to_level(score: float) -> RiskLevel:
        """Convert numeric score to risk level."""
        if score >= 85:
            return RiskLevel.CRITICAL
        elif score >= 70:
            return RiskLevel.HIGH
        elif score >= 40:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW

    @staticmethod
    def _extract_features(temperature, humidity, wind_speed,
                          vegetation_type, vegetation_density, recent_rainfall_mm) -> list[float]:
        """Extract numeric features for ML model input."""
        flammability = VEGETATION_FLAMMABILITY.get(vegetation_type.lower(), 0.5)
        return [
            temperature / 45.0,
            humidity / 100.0,
            wind_speed / 80.0,
            flammability,
            vegetation_density,
            recent_rainfall_mm / 50.0,
        ]
