"""Import models so metadata and relationships are registered."""

from app.models.task import Task
from app.models.user import User

__all__ = ["Task", "User"]
