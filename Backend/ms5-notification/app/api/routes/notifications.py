"""REST API routes for notification management."""

from fastapi import APIRouter, HTTPException, Query

from app.models.notification import Notification
from app.services.ai.anomaly_detector import AnomalyDetector

router = APIRouter()
anomaly_detector = AnomalyDetector()


@router.get("/")
async def list_notifications(
    status: str | None = None,
    event_type: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
):
    """List notifications with optional filters."""
    query = {}
    if status:
        query["status"] = status
    if event_type:
        query["event_type"] = event_type

    notifications = (
        await Notification.find(query)
        .sort("-created_at")
        .skip(offset)
        .limit(limit)
        .to_list()
    )
    total = await Notification.find(query).count()
    return {"data": notifications, "total": total, "limit": limit, "offset": offset}


@router.get("/{notification_id}")
async def get_notification(notification_id: str):
    """Get a single notification by ID."""
    notification = await Notification.get(notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notification


@router.get("/history")
async def notification_history(limit: int = Query(default=100, le=500)):
    """Get delivery history."""
    from app.models.notification import DeliveryAttempt
    attempts = await DeliveryAttempt.find_all().sort("-attempted_at").limit(limit).to_list()
    return {"data": attempts}


@router.get("/analytics")
async def ai_analytics():
    """Return AI-driven analytics: anomaly stats, priority distribution."""
    stats = anomaly_detector.get_stats()

    # Priority distribution
    pipeline = [
        {"$group": {"_id": "$priority", "count": {"$sum": 1}}},
    ]
    priority_dist = await Notification.aggregate(pipeline).to_list()

    return {
        "anomaly_stats": stats,
        "priority_distribution": {item["_id"]: item["count"] for item in priority_dist},
    }
