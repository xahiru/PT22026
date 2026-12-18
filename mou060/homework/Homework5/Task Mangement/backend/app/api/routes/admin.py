"""Administrator endpoints. The admin role is checked on every route."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.admin import AdminAnalytics, AdminSummary, UserPage, UserStatusUpdate
from app.schemas.auth import UserPublic
from app.services import admin as admin_service

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/summary", response_model=AdminSummary)
def admin_summary(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminSummary:
    return admin_service.summary(db)


@router.get("/users", response_model=UserPage)
def admin_users(
    q: str | None = Query(default=None, max_length=255),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserPage:
    return admin_service.list_users(db, q=q, page=page, page_size=page_size)


@router.patch("/users/{user_id}/status", response_model=UserPublic)
def admin_user_status(
    user_id: UUID,
    data: UserStatusUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> User:
    return admin_service.set_user_active(db, current_user, user_id, data.is_active)


@router.get("/analytics", response_model=AdminAnalytics)
def admin_analytics(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminAnalytics:
    return admin_service.analytics(db)
