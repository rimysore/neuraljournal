"""
Health check endpoints for NeuralJournal API.
"""
from fastapi import APIRouter
from datetime import datetime
from app.config import settings
from app.models.schemas import HealthStatus
from app.database.chroma_db import chroma_manager

router = APIRouter()


@router.get("/health", response_model=HealthStatus)
async def health_check():
    """
    Health check endpoint.
    Returns system status and service health.
    """
    services = {}
    
    # Check ChromaDB
    try:
        if chroma_manager.initialized:
            stats = chroma_manager.get_collection_stats()
            services["chromadb"] = f"healthy ({stats.get('document_count', 0)} docs)"
        else:
            services["chromadb"] = "not initialized"
    except Exception as e:
        services["chromadb"] = f"error: {str(e)}"
    
    # Check LLM service
    try:
        from app.services.llm_service import llm_service
        services["llm"] = f"healthy (model: {llm_service.model})"
    except Exception as e:
        services["llm"] = f"error: {str(e)}"
    
    return HealthStatus(
        status="healthy",
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.utcnow(),
        services=services
    )


@router.get("/ping")
async def ping():
    """Simple ping endpoint."""
    return {"status": "pong", "timestamp": datetime.utcnow().isoformat()}
