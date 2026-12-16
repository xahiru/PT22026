"""Create an isolated database and a test client."""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine.url import make_url

source_url = make_url(os.environ["DATABASE_URL"])
maintenance = create_engine(
    source_url.set(database="postgres"),
    isolation_level="AUTOCOMMIT",
)
with maintenance.connect() as connection:
    exists = connection.execute(
        text("SELECT 1 FROM pg_database WHERE datname = 'taskflow_test'")
    ).scalar()
    if not exists:
        connection.execute(text("CREATE DATABASE taskflow_test"))
maintenance.dispose()

os.environ["DATABASE_URL"] = source_url.set(database="taskflow_test").render_as_string(
    hide_password=False
)

import app.models  # noqa: E402, F401
from app.core.config import get_settings  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal, get_engine  # noqa: E402
from app.main import app  # noqa: E402

get_settings.cache_clear()
get_engine.cache_clear()

Base.metadata.drop_all(bind=get_engine())
Base.metadata.create_all(bind=get_engine())


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clean_tables():
    yield
    with get_engine().begin() as connection:
        connection.execute(text("TRUNCATE TABLE tasks, users CASCADE"))
