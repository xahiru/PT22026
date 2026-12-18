"""Task rules. Every query is limited to the signed-in owner."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.enums import TaskPriority, TaskStatus
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskPage, TaskPublic, TaskSummary, TaskUpdate
from app.services.exceptions import NotFoundError


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _owned_statement(user_id: uuid.UUID, q: str | None, status: TaskStatus | None, priority: TaskPriority | None):
    statement = select(Task).where(Task.user_id == user_id)
    if status is not None:
        statement = statement.where(Task.status == status.value)
    if priority is not None:
        statement = statement.where(Task.priority == priority.value)
    if q:
        statement = statement.where(Task.title.ilike(f"%{_escape_like(q.strip())}%", escape="\\"))
    return statement


def _get_owned_task(db: Session, user: User, task_id: uuid.UUID) -> Task:
    task = db.get(Task, task_id)
    if task is None or task.user_id != user.id:
        raise NotFoundError("Task not found.")
    return task


def list_tasks(
    db: Session,
    user: User,
    *,
    q: str | None,
    status: TaskStatus | None,
    priority: TaskPriority | None,
    page: int,
    page_size: int,
) -> TaskPage:
    statement = _owned_statement(user.id, q, status, priority)
    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    rows = db.scalars(
        statement.order_by(Task.updated_at.desc(), Task.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return TaskPage(
        items=[TaskPublic.model_validate(row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


def create_task(db: Session, user: User, data: TaskCreate) -> Task:
    task = Task(
        user_id=user.id,
        title=data.title,
        description=data.description,
        status=data.status.value,
        priority=data.priority.value,
        due_date=data.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, user: User, task_id: uuid.UUID) -> Task:
    return _get_owned_task(db, user, task_id)


def update_task(db: Session, user: User, task_id: uuid.UUID, data: TaskUpdate) -> Task:
    task = _get_owned_task(db, user, task_id)
    changes = data.model_dump(exclude_unset=True)
    if "title" in changes:
        task.title = changes["title"]
    if "description" in changes:
        task.description = changes["description"]
    if "status" in changes and changes["status"] is not None:
        task.status = changes["status"].value
    if "priority" in changes and changes["priority"] is not None:
        task.priority = changes["priority"].value
    if "due_date" in changes:
        task.due_date = changes["due_date"]
    task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, user: User, task_id: uuid.UUID) -> None:
    task = _get_owned_task(db, user, task_id)
    db.delete(task)
    db.commit()


def task_summary(db: Session, user: User) -> TaskSummary:
    rows = db.execute(
        select(Task.status, func.count())
        .where(Task.user_id == user.id)
        .group_by(Task.status)
    ).all()
    counts = {status: count for status, count in rows}
    todo = counts.get(TaskStatus.TODO.value, 0)
    in_progress = counts.get(TaskStatus.IN_PROGRESS.value, 0)
    completed = counts.get(TaskStatus.COMPLETED.value, 0)
    return TaskSummary(
        total=todo + in_progress + completed,
        todo=todo,
        in_progress=in_progress,
        completed=completed,
    )
