"""REST API routes for forest management."""

from fastapi import APIRouter, HTTPException

from app.models.forest import Forest, ForestZone

router = APIRouter()


@router.post("/", status_code=201)
async def create_forest(data: dict):
    """Create a new forest."""
    forest = Forest(**data)
    await forest.insert()
    return forest


@router.get("/")
async def list_forests(region: str | None = None):
    """List all forests, optionally filtered by region."""
    query = {"region": region} if region else {}
    forests = await Forest.find(query).to_list()
    return {"data": forests, "total": len(forests)}


@router.get("/{forest_id}")
async def get_forest(forest_id: str):
    """Get a single forest by ID."""
    forest = await Forest.get(forest_id)
    if not forest:
        raise HTTPException(status_code=404, detail="Forest not found")
    return forest


@router.put("/{forest_id}")
async def update_forest(forest_id: str, data: dict):
    """Update a forest."""
    forest = await Forest.get(forest_id)
    if not forest:
        raise HTTPException(status_code=404, detail="Forest not found")
    await forest.update({"$set": data})
    return await Forest.get(forest_id)


@router.post("/{forest_id}/zones", status_code=201)
async def create_zone(forest_id: str, data: dict):
    """Create a new zone within a forest."""
    forest = await Forest.get(forest_id)
    if not forest:
        raise HTTPException(status_code=404, detail="Forest not found")
    zone = ForestZone(forest_id=forest_id, **data)
    await zone.insert()
    return zone
