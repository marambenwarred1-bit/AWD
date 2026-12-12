"""
MS3 — AI-Powered Forest Management & Risk Assessment
FastAPI application entry point.

Swagger UI available at: http://localhost:8083/docs
"""

from fastapi import FastAPI

app = FastAPI(
    title="MS3 — AI Forest Management & Risk Assessment",
    description="Gestion des forêts, zones et évaluation du risque avec IA (scikit-learn).",
    version="1.0.0",
)


@app.get("/api/hello", tags=["Hello"])
async def hello():
    """Point de test MS3 — Forest Management & Risk Assessment."""
    return {"message": "Hello World from MS3 — AI Forest Management & Risk Assessment!"}
