from http import HTTPStatus

import structlog
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from cache import RedisClient
from database import DBSession

# Remeber to block the health endpoints at the reverse proxy level
# (e.g., Nginx, Traefik) to prevent abuse and ensure that only
# trusted sources can access them.
router = APIRouter(prefix="/health", tags=["Health Check"])

logger = structlog.get_logger("health_router")

NOT_READY_RESPONSE = JSONResponse(
    status_code=HTTPStatus.SERVICE_UNAVAILABLE.value,
    content={"status": "not ready"},
)


@router.get("/startup")
async def health_check(request: Request):
    """
    Health check endpoint to verify that the application is running.
    """

    if not getattr(request.app.state, "startup_complete", False):
        return JSONResponse(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE.value,
            content={"status": "starting up"},
        )

    return {"status": "healthy"}


@router.get("/ready")
async def readiness_check(request: Request, redis: RedisClient, db_session: DBSession):
    """
    Readiness check endpoint to verify that the application is ready to serve requests.
    """

    if not getattr(request.app.state, "startup_complete", False):
        return NOT_READY_RESPONSE

    # Check database connectivity
    try:
        query = text("SELECT 1")
        async with db_session.begin():
            await db_session.execute(query)
    except Exception as e:
        logger.error("Database connectivity check failed", error=str(e))
        return NOT_READY_RESPONSE

    # Check Redis connectivity
    try:
        await redis.ping()
    except Exception as e:
        logger.error("Redis connectivity check failed", error=str(e))
        return NOT_READY_RESPONSE

    return {"status": "ready"}


@router.get("/live")
async def liveness_check():
    """
    Liveness check endpoint to verify that the application is alive.
    """
    return {"status": "alive"}
