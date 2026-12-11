from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.db import check_db

health_router = APIRouter(prefix="/health", tags=["Health"])


@health_router.get("")
async def health():
    db_healthy = await check_db()
    if db_healthy:
        return JSONResponse(
            content={
                "status": "healthy",
                "database": "connected"
            },
            status_code=200
        )

    return JSONResponse(
        content={
            "status": "unhealthy",
            "database": "disconnected"
        },
        status_code=503
    )