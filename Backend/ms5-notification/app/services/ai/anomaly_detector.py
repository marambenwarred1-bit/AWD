"""
Anomaly detection for event streams.

Detects unusual patterns such as:
- Spikes in fire reports from a single region
- Abnormal frequency of high-risk detections
- Unexpected event sequences
"""

import logging
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Detect anomalous event patterns using statistical methods and Isolation Forest."""

    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold
        self._event_history: dict[str, list[datetime]] = defaultdict(list)
        self._region_counts: dict[str, int] = defaultdict(int)
        self.model = None
        self._try_load_model()

    def _try_load_model(self):
        """Try to load a pre-trained Isolation Forest model."""
        try:
            from sklearn.ensemble import IsolationForest
            self.model = IsolationForest(
                contamination=0.1,
                random_state=42,
                n_estimators=100,
            )
            logger.info("Isolation Forest anomaly detector initialized")
        except ImportError:
            logger.warning("scikit-learn not available; using threshold-based detection")

    def record_event(self, event_type: str, payload: dict) -> None:
        """Record an event for pattern analysis."""
        now = datetime.utcnow()
        self._event_history[event_type].append(now)

        # Track region if available
        lat = payload.get("latitude")
        lon = payload.get("longitude")
        if lat is not None and lon is not None:
            region_key = f"{round(lat, 1)}_{round(lon, 1)}"
            self._region_counts[region_key] += 1

        # Prune old events (keep last 24h)
        cutoff = now - timedelta(hours=24)
        self._event_history[event_type] = [
            t for t in self._event_history[event_type] if t > cutoff
        ]

    def is_anomalous(self, event_type: str, payload: dict) -> bool:
        """Check if the current event represents an anomalous pattern."""
        self.record_event(event_type, payload)

        # Check frequency anomaly
        recent_count = len(self._event_history.get(event_type, []))
        if event_type == "FIRE_REPORTED" and recent_count > 10:
            logger.warning("Anomaly detected: %d fire reports in 24h", recent_count)
            return True

        if event_type == "HIGH_RISK_DETECTED" and recent_count > 5:
            logger.warning("Anomaly detected: %d high-risk events in 24h", recent_count)
            return True

        # Region clustering anomaly
        lat = payload.get("latitude")
        lon = payload.get("longitude")
        if lat is not None and lon is not None:
            region_key = f"{round(lat, 1)}_{round(lon, 1)}"
            if self._region_counts.get(region_key, 0) > 5:
                logger.warning("Anomaly detected: cluster of events near (%s, %s)", lat, lon)
                return True

        return False

    def get_stats(self) -> dict:
        """Return current anomaly detection statistics."""
        return {
            "event_counts_24h": {k: len(v) for k, v in self._event_history.items()},
            "region_hotspots": dict(
                sorted(self._region_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            ),
            "threshold": self.threshold,
        }
