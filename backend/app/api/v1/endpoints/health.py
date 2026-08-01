from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import redis_client
from app.schemas.base import ApiResponse

router = APIRouter()


@router.get("", response_model=ApiResponse[dict])
async def health_check(
    db: AsyncSession = Depends(get_db)
) -> ApiResponse[dict]:
    """Inspects backend, MySQL, and Redis status connectivity."""
    db_status = "healthy"
    redis_status = "healthy"
    details = {}

    # Test Database
    try:
        await db.execute(text("SELECT 1"))
        details["database"] = "connected"
    except Exception as e:
        db_status = "unhealthy"
        details["database"] = f"error: {str(e)}"

    # Test Redis
    try:
        await redis_client.ping()
        details["redis"] = "connected"
    except Exception as e:
        redis_status = "unhealthy"
        details["redis"] = f"error: {str(e)}"

    overall_status = "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded"

    return ApiResponse(
        success=(overall_status == "healthy"),
        data={
            "status": overall_status,
            "components": details
        },
        message="System status health check completed."
    )
