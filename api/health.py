from fastapi import APIRouter
from datetime import datetime
from core.cache import cache_manager

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with cache statistics."""
    cache_stats = cache_manager.stats
    
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "cache": cache_stats,
        "version": "1.0.0"
    }
