"""
NLP-based event summarization.

Generates human-readable notification messages from raw event payloads
using transformer models (BART / T5) or template-based fallback.
"""

import logging

logger = logging.getLogger(__name__)

# Template-based summaries (used as fallback or when model is loading)
TEMPLATES = {
    "FIRE_REPORTED": (
        "🔥 Nouveau signalement d'incendie « {title} » "
        "à la position ({latitude}, {longitude}). Statut : {status}."
    ),
    "FIRE_STATUS_CHANGED": (
        "🔄 Le statut du signalement #{fireReportId} "
        "est passé de {oldStatus} à {newStatus}."
    ),
    "HIGH_RISK_DETECTED": (
        "⚠️ Risque {riskLevel} détecté en zone #{forestZoneId} — "
        "score de risque : {riskScore:.1f}."
    ),
    "VOLUNTEER_ASSIGNED": (
        "👨‍🚒 Équipe #{teamId} affectée à l'intervention #{interventionId} "
        "pour le signalement #{fireReportId}."
    ),
    "INTERVENTION_COMPLETED": (
        "✅ Intervention #{interventionId} terminée "
        "pour le signalement #{fireReportId}."
    ),
    "RESOURCE_ASSIGNED": (
        "🚒 Ressource #{resourceId} affectée à l'intervention #{interventionId}."
    ),
    "MAINTENANCE_OVERDUE": (
        "🔧 Maintenance en retard pour l'équipement #{equipmentId} — "
        "dernière inspection : {lastInspectionDate}."
    ),
}


class EventSummarizer:
    """Generate human-readable notification content from event payloads."""

    def __init__(self, model_name: str | None = None):
        self.pipeline = None
        if model_name:
            try:
                from transformers import pipeline as hf_pipeline
                self.pipeline = hf_pipeline("summarization", model=model_name)
                logger.info("NLP summarizer loaded: %s", model_name)
            except Exception:
                logger.warning(
                    "NLP model %s unavailable, using template-based summarization",
                    model_name,
                )

    def summarize(self, event_type: str, payload: dict) -> str:
        """Generate a notification message for the given event."""
        # Template-based summarization (reliable and deterministic)
        template = TEMPLATES.get(event_type)
        if template:
            try:
                return template.format(**payload)
            except KeyError:
                pass

        # Fallback: build a generic message
        return f"Événement {event_type} reçu avec les données : {payload}"

    def summarize_with_ai(self, raw_text: str) -> str:
        """Use NLP model for free-form text summarization (optional)."""
        if self.pipeline is None:
            return raw_text[:200]
        result = self.pipeline(raw_text, max_length=100, min_length=30, do_sample=False)
        return result[0]["summary_text"]
