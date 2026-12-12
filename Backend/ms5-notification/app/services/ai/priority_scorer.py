"""
AI-driven notification priority scoring.

Uses a trained classifier to predict urgency level (LOW, MEDIUM, HIGH, CRITICAL)
based on event context features: event type, risk score, location, time of day, etc.
"""

import logging
from enum import Enum

import numpy as np

logger = logging.getLogger(__name__)


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# Feature weights for rule-based fallback when ML model is unavailable
EVENT_TYPE_WEIGHTS = {
    "FIRE_REPORTED": 0.7,
    "FIRE_STATUS_CHANGED": 0.5,
    "HIGH_RISK_DETECTED": 0.9,
    "VOLUNTEER_ASSIGNED": 0.4,
    "INTERVENTION_COMPLETED": 0.3,
    "RESOURCE_ASSIGNED": 0.4,
    "MAINTENANCE_OVERDUE": 0.6,
}


class PriorityScorer:
    """Score notification priority using ML model with rule-based fallback."""

    def __init__(self, model_path: str | None = None):
        self.model = None
        if model_path:
            try:
                import joblib
                self.model = joblib.load(model_path)
                logger.info("Priority ML model loaded from %s", model_path)
            except Exception:
                logger.warning("ML model not found at %s, using rule-based scoring", model_path)

    def score(self, event_type: str, payload: dict) -> Priority:
        """Compute priority for a notification based on event context."""
        if self.model is not None:
            return self._ml_score(event_type, payload)
        return self._rule_based_score(event_type, payload)

    def _ml_score(self, event_type: str, payload: dict) -> Priority:
        """Use trained ML model for priority prediction."""
        features = self._extract_features(event_type, payload)
        prediction = self.model.predict(np.array([features]))[0]
        return Priority(prediction)

    def _rule_based_score(self, event_type: str, payload: dict) -> Priority:
        """Fallback: rule-based priority scoring."""
        base_weight = EVENT_TYPE_WEIGHTS.get(event_type, 0.5)

        # Boost for high-risk context
        risk_score = payload.get("riskScore", 0)
        if risk_score > 80:
            base_weight = min(base_weight + 0.2, 1.0)

        status = payload.get("status", "")
        if status in ("CRITICAL", "IN_PROGRESS"):
            base_weight = min(base_weight + 0.15, 1.0)

        # Map weight to priority
        if base_weight >= 0.85:
            return Priority.CRITICAL
        elif base_weight >= 0.65:
            return Priority.HIGH
        elif base_weight >= 0.4:
            return Priority.MEDIUM
        return Priority.LOW

    @staticmethod
    def _extract_features(event_type: str, payload: dict) -> list[float]:
        """Extract numeric features for ML model input."""
        return [
            EVENT_TYPE_WEIGHTS.get(event_type, 0.5),
            payload.get("riskScore", 0) / 100.0,
            payload.get("latitude", 0) / 90.0,
            payload.get("longitude", 0) / 180.0,
            1.0 if payload.get("status") in ("CRITICAL", "HIGH") else 0.0,
        ]
