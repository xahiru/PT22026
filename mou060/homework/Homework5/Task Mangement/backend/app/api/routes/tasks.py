"""Endpoints for the signed-in user's own tasks."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.enums import TaskPriority, TaskStatus
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskPage, TaskPublic, TaskSummary, TaskUpdate
from app.services import tasks as task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/summary", response_model=TaskSummary)
def task_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskSummary:
    return task_service.task_summary(db, current_user)


@router.get("", response_model=TaskPage)
def list_tasks(
    q: str | None = Query(default=None, max_length=180),
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskPage:
    return task_service.list_tasks(
        db,
        current_user,
        q=q,
        status=status,
        priority=priority,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=TaskPublic, status_code=201)
def create_task(
    data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Task:
    return task_service.create_task(db, current_user, data)


@router.get("/{task_id}", response_model=TaskPublic)
def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Task:
    return task_service.get_task(db, current_user, task_id)


@router.patch("/{task_id}", response_model=TaskPublic)
def update_task(
    task_id: UUID,
    data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Task:
    return task_service.update_task(db, current_user, task_id, data)


@router.delete("/{task_id}", status_code=204, response_model=None)
def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    task_service.delete_task(db, current_user, task_id)
    return Response(status_code=204)
