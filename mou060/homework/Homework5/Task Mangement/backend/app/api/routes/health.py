"""Process and database health endpoints."""

import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.db.session import check_database

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Process liveness. This does not check the database."""
    return {"status": "ok"}


@router.get("/health/ready", response_model=None)
def readiness() -> JSONResponse:
    """Readiness, including a live database connection."""
    try:
        check_database()
    except Exception as exc:
        logger.error("database readiness check failed: %s", type(exc).__name__)
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "database": "unavailable"},
        )
    return JSONResponse(status_code=200, content={"status": "ok", "database": "ok"})
