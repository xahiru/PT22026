"""Admin request and response schemas."""

from datetime import date

from pydantic import BaseModel, ConfigDict

from app.schemas.auth import UserPublic


class UserStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_active: bool


class UserPage(BaseModel):
    items: list[UserPublic]
    total: int
    page: int
    page_size: int


class CountSlice(BaseModel):
    key: str
    count: int


class DayCount(BaseModel):
    day: date
    count: int


class AdminAnalytics(BaseModel):
    total_users: int
    active_users: int
    inactive_users: int
    total_tasks: int
    completed_tasks: int
    overdue_tasks: int
    tasks_without_due_date: int
    completion_rate: int
    tasks_by_status: list[CountSlice]
    tasks_by_priority: list[CountSlice]
    tasks_created: list[DayCount]
    accounts_created: list[DayCount]


class AdminSummary(BaseModel):
    total_users: int
    active_users: int
    total_tasks: int
    completed_tasks: int
