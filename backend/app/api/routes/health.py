"""Health check and monitoring endpoints."""
from fastapi import APIRouter
from app.database.mongodb import get_database
from app.utils.logger import logger

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """Health check endpoint with dependency status."""
    try:
        db = await get_database()
        await db.client.admin.command("ping")
        
        return {
            "status": "healthy",
            "database": "connected",
            "services": {
                "mongodb": "connected"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }
