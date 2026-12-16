"""Account registration and login."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
    verify_password_or_dummy,
)
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    PasswordChange,
    ProfileUpdate,
    RegisterRequest,
    TokenResponse,
    UserPublic,
)
from app.services.exceptions import AuthError, BusinessError


def register_user(db: Session, data: RegisterRequest) -> User:
    existing = db.scalar(select(User).where(User.email == data.email))
    if existing is not None:
        raise BusinessError("An account with this email already exists.")
    user = User(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role="user",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, data: LoginRequest) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == data.email))
    password_ok = verify_password_or_dummy(
        data.password,
        user.password_hash if user is not None else None,
    )
    if user is None or not password_ok or not user.is_active:
        raise AuthError("Invalid email or password.")
    return TokenResponse(
        access_token=create_access_token(user.id),
        user=UserPublic.model_validate(user),
    )


def update_profile(db: Session, user: User, data: ProfileUpdate) -> User:
    user.full_name = data.full_name
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, user: User, data: PasswordChange) -> None:
    if not verify_password(data.current_password, user.password_hash):
        raise BusinessError("Current password is incorrect.")
    if data.current_password == data.new_password:
        raise BusinessError("Choose a different password from the one you use now.")
    user.password_hash = hash_password(data.new_password)
    db.commit()
