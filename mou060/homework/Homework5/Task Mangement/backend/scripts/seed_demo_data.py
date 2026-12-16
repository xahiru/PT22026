"""Insert the demo users and tasks.

Safe to run more than once. Existing emails are left unchanged, and a task
is skipped when that owner already has a task with the same title. Each run
also places the demo accounts and their tasks across the last 14 days, so
analytics is not a single-day spike. Passwords are not reset.

Run inside the backend container:

    python scripts/seed_demo_data.py
"""

import csv
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select, update

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.task import Task
from app.models.user import User

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
STATUSES = {"todo", "in_progress", "completed"}
PRIORITIES = {"low", "medium", "high"}
WINDOW_DAYS = 14


def _moment(day_index: int, salt: int, today: datetime) -> datetime:
    """A UTC time on one day in the window. Day 0 is the oldest day."""
    day = (today - timedelta(days=WINDOW_DAYS - 1 - day_index)).date()
    return datetime(
        day.year,
        day.month,
        day.day,
        8 + (salt % 10),
        (salt * 17) % 60,
        (salt * 11) % 60,
        tzinfo=timezone.utc,
    )


def _spread_activity(session, ordered_emails: list[str], task_rows: list[dict[str, str]], owners: dict[str, User]) -> None:
    """Give demo accounts and their tasks created times across the last 14 days.

    Accounts and tasks are each round-robined through the window, so every
    day gets a similar count. Uses a direct update so the model's automatic
    updated-at clock does not pull every row back to now.
    """
    today = datetime.now(timezone.utc)
    tasks_for: dict[str, list[dict[str, str]]] = {email: [] for email in ordered_emails}
    for row in task_rows:
        email = row["owner_email"].strip().lower()
        if email in tasks_for:
            tasks_for[email].append(row)

    task_cursor = 0
    for user_index, email in enumerate(ordered_emails):
        user = owners[email]
        signup = _moment(user_index % WINDOW_DAYS, user_index, today)
        session.execute(
            update(User).where(User.id == user.id).values(created_at=signup, updated_at=signup)
        )
        for row in tasks_for[email]:
            moment = _moment(task_cursor % WINDOW_DAYS, task_cursor, today)
            task_cursor += 1
            session.execute(
                update(Task)
                .where(Task.user_id == user.id, Task.title == row["title"].strip())
                .values(created_at=moment, updated_at=moment)
            )


def _rows(name: str) -> list[dict[str, str]]:
    path = DATA_DIR / name
    if not path.is_file():
        print(f"missing data file: {path}", file=sys.stderr)
        sys.exit(1)
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    user_rows = _rows("users.csv")
    task_rows = _rows("tasks.csv")
    if len(user_rows) != 100 or len(task_rows) != 500:
        print(
            f"expected 100 users and 500 tasks, found {len(user_rows)} and {len(task_rows)}",
            file=sys.stderr,
        )
        sys.exit(1)

    created_users = 0
    skipped_users = 0
    created_tasks = 0
    skipped_tasks = 0

    with SessionLocal() as session:
        owners: dict[str, User] = {}
        for row in user_rows:
            email = row["email"].strip().lower()
            full_name = row["full_name"].strip()
            password = row["password"]
            if "@gmail.com" not in email:
                print(f"demo emails must use gmail.com: {email}", file=sys.stderr)
                sys.exit(1)
            existing = session.scalar(select(User).where(User.email == email))
            if existing is not None:
                owners[email] = existing
                skipped_users += 1
                continue
            user = User(
                full_name=full_name,
                email=email,
                password_hash=hash_password(password),
                role="user",
                is_active=True,
            )
            session.add(user)
            session.flush()
            owners[email] = user
            created_users += 1

        for row in task_rows:
            email = row["owner_email"].strip().lower()
            owner = owners.get(email)
            if owner is None:
                owner = session.scalar(select(User).where(User.email == email))
            if owner is None:
                print(f"no user for task owner {email}", file=sys.stderr)
                sys.exit(1)
            title = row["title"].strip()
            status = row["status"].strip()
            priority = row["priority"].strip()
            if status not in STATUSES or priority not in PRIORITIES:
                print(f"invalid status or priority for {title}", file=sys.stderr)
                sys.exit(1)
            already = session.scalar(
                select(Task.id).where(Task.user_id == owner.id, Task.title == title)
            )
            if already is not None:
                skipped_tasks += 1
                continue
            due_text = row["due_date"].strip()
            session.add(
                Task(
                    user_id=owner.id,
                    title=title,
                    description=row["description"].strip() or None,
                    status=status,
                    priority=priority,
                    due_date=date.fromisoformat(due_text) if due_text else None,
                )
            )
            created_tasks += 1

        session.flush()
        _spread_activity(session, [row["email"].strip().lower() for row in user_rows], task_rows, owners)
        session.commit()

    print(f"users created={created_users} skipped={skipped_users}")
    print(f"tasks created={created_tasks} skipped={skipped_tasks}")
    print("Demo passwords are the last name plus 2026. Example: Haddad2026")


if __name__ == "__main__":
    main()
