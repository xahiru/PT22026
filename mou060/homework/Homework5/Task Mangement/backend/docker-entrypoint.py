"""Wait for PostgreSQL, validate configuration, then start the API."""

import os
import sys
import time

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def validate_configuration() -> None:
    from pydantic import ValidationError

    from app.core.config import get_settings

    try:
        get_settings()
    except ValidationError as exc:
        print("Invalid configuration.", file=sys.stderr)
        for err in exc.errors():
            location = ".".join(str(part) for part in err["loc"])
            print(f"  - {location}: {err['msg']}", file=sys.stderr)
        sys.exit(1)


def wait_for_database() -> None:
    from app.core.config import get_settings

    engine = create_engine(get_settings().database_url, pool_pre_ping=True)
    attempts = 30
    for attempt in range(1, attempts + 1):
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            engine.dispose()
            print("database is ready", flush=True)
            return
        except SQLAlchemyError as exc:
            print(
                f"waiting for database ({attempt}/{attempts}): {type(exc).__name__}",
                flush=True,
            )
            time.sleep(2)
    engine.dispose()
    print("database was not ready in time", file=sys.stderr)
    sys.exit(1)


def run_migrations() -> None:
    from alembic import command
    from alembic.config import Config

    from app.core.config import get_settings

    configuration = Config("/app/alembic.ini")
    database_url = get_settings().database_url
    configuration.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    try:
        command.upgrade(configuration, "head")
    except Exception as exc:
        message = str(exc).replace(database_url, "DATABASE_URL")
        print(f"migration failed: {type(exc).__name__}: {message}", file=sys.stderr)
        sys.exit(1)
    print("migrations applied", flush=True)


def seed_administrator() -> None:
    from app.db.seed import seed_admin

    print(f"admin seed {seed_admin()}", flush=True)


def main() -> None:
    validate_configuration()
    wait_for_database()
    run_migrations()
    seed_administrator()
    command = ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
    if os.environ.get("UVICORN_RELOAD") == "1":
        command.append("--reload")
    os.execvp("uvicorn", command)


if __name__ == "__main__":
    main()
