"""
Environmental data analysis with anomaly detection.

Detects unusual environmental patterns that may indicate
elevated fire risk:
- Temperature spikes
- Prolonged low humidity
- Unusual wind patterns
- Drought conditions
"""

import logging
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np

logger = logging.getLogger(__name__)


class EnvironmentalAnalyzer:
    """Analyze environmental data streams and detect anomalies."""

    def __init__(self):
        self._history: dict[str, list[dict]] = defaultdict(list)
        self.model = None
        self._try_init_model()

    def _try_init_model(self):
        """Try to initialize Isolation Forest anomaly detector."""
        try:
            from sklearn.ensemble import IsolationForest
            self.model = IsolationForest(
                contamination=0.1,
                random_state=42,
                n_estimators=100,
            )
            logger.info("Environmental anomaly detector (Isolation Forest) initialized")
        except ImportError:
            logger.warning("scikit-learn not available; using threshold-based detection")

    def record_observation(self, zone_id: str, data: dict) -> None:
        """Record an environmental observation for a zone."""
        entry = {**data, "recorded_at": datetime.utcnow()}
        self._history[zone_id].append(entry)

        # Keep last 7 days
        cutoff = datetime.utcnow() - timedelta(days=7)
        self._history[zone_id] = [
            e for e in self._history[zone_id]
            if e.get("recorded_at", datetime.min) > cutoff
        ]

    def analyze(self, zone_id: str, temperature: float,
                humidity: float, wind_speed: float) -> dict:
        """
        Analyze an environmental observation and return insights.

        Returns dict with:
        - is_anomalous: bool
        - alerts: list of string alerts
        - trend: temperature/humidity trend over recent data
        - drought_index: simple drought indicator
        """
        self.record_observation(zone_id, {
            "temperature": temperature,
            "humidity": humidity,
            "wind_speed": wind_speed,
        })

        alerts = []
        is_anomalous = False

        # Threshold-based alerts
        if temperature > 40:
            alerts.append(f"Température extrême : {temperature}°C")
            is_anomalous = True
        if humidity < 15:
            alerts.append(f"Humidité critique : {humidity}%")
            is_anomalous = True
        if wind_speed > 60:
            alerts.append(f"Vent violent : {wind_speed} km/h")
            is_anomalous = True

        # Trend analysis (last observations for the zone)
        history = self._history.get(zone_id, [])
        trend = self._compute_trend(history)

        if trend.get("temp_rising") and trend.get("humidity_dropping"):
            alerts.append("Tendance dangereuse : température en hausse + humidité en baisse")
            is_anomalous = True

        # Simple drought index
        avg_humidity = np.mean([h.get("humidity", 50) for h in history]) if history else 50
        drought_index = max(0.0, min(1.0, 1.0 - avg_humidity / 100.0))

        if drought_index > 0.7:
            alerts.append(f"Indice de sécheresse élevé : {drought_index:.2f}")

        return {
            "is_anomalous": is_anomalous,
            "alerts": alerts,
            "trend": trend,
            "drought_index": round(drought_index, 2),
            "observations_count": len(history),
        }

    @staticmethod
    def _compute_trend(history: list[dict]) -> dict:
        """Compute temperature and humidity trends from recent observations."""
        if len(history) < 3:
            return {"temp_rising": False, "humidity_dropping": False}

        recent = history[-5:]
        temps = [h.get("temperature", 0) for h in recent]
        humids = [h.get("humidity", 50) for h in recent]

        # Simple trend: compare last value to average of previous values
        temp_rising = temps[-1] > np.mean(temps[:-1]) + 2 if len(temps) > 1 else False
        humidity_dropping = humids[-1] < np.mean(humids[:-1]) - 5 if len(humids) > 1 else False

        return {
            "temp_rising": bool(temp_rising),
            "humidity_dropping": bool(humidity_dropping),
            "avg_temperature": round(float(np.mean(temps)), 1),
            "avg_humidity": round(float(np.mean(humids)), 1),
        }

    def get_zone_stats(self, zone_id: str) -> dict:
        """Get environmental statistics for a zone."""
        history = self._history.get(zone_id, [])
        if not history:
            return {"message": "No data available"}

        temps = [h.get("temperature", 0) for h in history]
        humids = [h.get("humidity", 50) for h in history]
        winds = [h.get("wind_speed", 0) for h in history]

        return {
            "zone_id": zone_id,
            "observations_count": len(history),
            "temperature": {"min": min(temps), "max": max(temps), "avg": round(np.mean(temps), 1)},
            "humidity": {"min": min(humids), "max": max(humids), "avg": round(np.mean(humids), 1)},
            "wind_speed": {"min": min(winds), "max": max(winds), "avg": round(np.mean(winds), 1)},
        }
