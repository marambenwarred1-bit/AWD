"""REST API routes for zone management."""

from fastapi import APIRouter, HTTPException

from app.models.forest import ForestZone, Vegetation

router = APIRouter()


@router.get("/{zone_id}")
async def get_zone(zone_id: str):
    """Get a single zone."""
    zone = await ForestZone.get(zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    return zone


@router.post("/{zone_id}/vegetation", status_code=201)
async def add_vegetation(zone_id: str, data: dict):
    """Add vegetation data to a zone."""
    zone = await ForestZone.get(zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    veg = Vegetation(zone_id=zone_id, **data)
    await veg.insert()
    return veg
