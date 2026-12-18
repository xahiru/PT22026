"""Administrator queries. Callers must already be admins.

Analytics returns counts only. It does not include task titles, descriptions,
or the account that owns a task.
"""

import uuid
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.enums import TaskPriority, TaskStatus
from app.models.task import Task
from app.models.user import User
from app.schemas.admin import AdminAnalytics, AdminSummary, CountSlice, DayCount, UserPage
from app.schemas.auth import UserPublic
from app.services.exceptions import BusinessError, NotFoundError
from app.services.tasks import _escape_like


def summary(db: Session) -> AdminSummary:
    total_users = db.scalar(select(func.count()).select_from(User)) or 0
    active_users = db.scalar(select(func.count()).select_from(User).where(User.is_active.is_(True))) or 0
    total_tasks = db.scalar(select(func.count()).select_from(Task)) or 0
    completed_tasks = db.scalar(
        select(func.count()).select_from(Task).where(Task.status == TaskStatus.COMPLETED.value)
    ) or 0
    return AdminSummary(
        total_users=total_users,
        active_users=active_users,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
    )


def list_users(db: Session, *, q: str | None, page: int, page_size: int) -> UserPage:
    statement = select(User)
    if q:
        pattern = f"%{_escape_like(q.strip())}%"
        statement = statement.where(
            or_(
                User.full_name.ilike(pattern, escape="\\"),
                User.email.ilike(pattern, escape="\\"),
            )
        )
    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    rows = db.scalars(
        statement.order_by(User.created_at.desc(), User.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return UserPage(
        items=[UserPublic.model_validate(row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


def set_user_active(db: Session, actor: User, user_id: uuid.UUID, is_active: bool) -> User:
    if actor.id == user_id:
        raise BusinessError("You cannot change the status of your own account.")
    target = db.get(User, user_id)
    if target is None:
        raise NotFoundError("User not found.")
    target.is_active = is_active
    db.commit()
    db.refresh(target)
    return target


def _count(db: Session, model, *criteria) -> int:
    statement = select(func.count()).select_from(model)
    if criteria:
        statement = statement.where(*criteria)
    return db.scalar(statement) or 0


def _grouped(db: Session, column, ordered_keys: list[str]) -> list[CountSlice]:
    rows = db.execute(select(column, func.count()).group_by(column)).all()
    found = {key: count for key, count in rows}
    return [CountSlice(key=key, count=found.get(key, 0)) for key in ordered_keys]


def _daily(db: Session, moment_column, start: date, today: date) -> list[DayCount]:
    day_expr = func.date(func.timezone("UTC", moment_column))
    window_start = datetime.combine(start, time.min, tzinfo=timezone.utc)
    rows = db.execute(
        select(day_expr, func.count()).where(moment_column >= window_start).group_by(day_expr)
    ).all()
    found: dict[date, int] = {}
    for day, count in rows:
        if isinstance(day, datetime):
            day = day.date()
        elif isinstance(day, str):
            day = date.fromisoformat(day[:10])
        found[day] = count
    series = []
    cursor = start
    while cursor <= today:
        series.append(DayCount(day=cursor, count=found.get(cursor, 0)))
        cursor += timedelta(days=1)
    return series


def analytics(db: Session) -> AdminAnalytics:
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=13)
    total_users = _count(db, User)
    active_users = _count(db, User, User.is_active.is_(True))
    total_tasks = _count(db, Task)
    completed_tasks = _count(db, Task, Task.status == TaskStatus.COMPLETED.value)
    overdue_tasks = _count(
        db,
        Task,
        Task.due_date.is_not(None),
        Task.due_date < today,
        Task.status != TaskStatus.COMPLETED.value,
    )
    tasks_without_due_date = _count(db, Task, Task.due_date.is_(None))
    completion_rate = round(completed_tasks * 100 / total_tasks) if total_tasks else 0
    return AdminAnalytics(
        total_users=total_users,
        active_users=active_users,
        inactive_users=total_users - active_users,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        overdue_tasks=overdue_tasks,
        tasks_without_due_date=tasks_without_due_date,
        completion_rate=completion_rate,
        tasks_by_status=_grouped(
            db,
            Task.status,
            [TaskStatus.TODO.value, TaskStatus.IN_PROGRESS.value, TaskStatus.COMPLETED.value],
        ),
        tasks_by_priority=_grouped(
            db,
            Task.priority,
            [TaskPriority.LOW.value, TaskPriority.MEDIUM.value, TaskPriority.HIGH.value],
        ),
        tasks_created=_daily(db, Task.created_at, start, today),
        accounts_created=_daily(db, User.created_at, start, today),
    )
