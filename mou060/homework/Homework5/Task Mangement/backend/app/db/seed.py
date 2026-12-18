"""Idempotent local administrator seed.

The email and password are read from the environment and the password is
hashed before it is stored. An existing account with that email is left
unchanged.
"""

import logging

from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User

logger = logging.getLogger(__name__)


def seed_admin() -> str:
    settings = get_settings()
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == settings.admin_email))
        if existing is not None:
            logger.info("admin seed skipped; account already exists")
            return "skipped"
        admin = User(
            full_name="Administrator",
            email=settings.admin_email,
            password_hash=hash_password(settings.admin_password.get_secret_value()),
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()
        logger.info("admin seed created")
        return "created"
