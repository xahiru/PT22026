"""Environment-backed application settings.

Required secrets have no code defaults. Copy `.env.example` to `.env`
and replace the sample values before starting the stack.
"""

from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    database_url: str
    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"

    @field_validator("jwt_algorithm")
    @classmethod
    def jwt_algorithm_is_hs256(cls, value: str) -> str:
        if value.upper() != "HS256":
            raise ValueError("JWT_ALGORITHM must be HS256")
        return "HS256"
    access_token_expire_minutes: int = Field(default=60, ge=1, le=1440)
    admin_email: str
    admin_password: SecretStr
    app_env: str = "development"

    @field_validator("database_url")
    @classmethod
    def database_url_uses_psycopg(cls, value: str) -> str:
        if not value.startswith("postgresql+psycopg://"):
            raise ValueError("DATABASE_URL must start with postgresql+psycopg://")
        return value

    @field_validator("jwt_secret_key")
    @classmethod
    def jwt_secret_is_present(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < 16:
            raise ValueError("JWT_SECRET_KEY must be at least 16 characters")
        return value

    @field_validator("admin_email")
    @classmethod
    def admin_email_is_usable(cls, value: str) -> str:
        email = value.strip().lower()
        if "@" not in email or email.startswith("@") or email.endswith("@"):
            raise ValueError("ADMIN_EMAIL must be an email address")
        return email

    @field_validator("admin_password")
    @classmethod
    def admin_password_is_present(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < 8:
            raise ValueError("ADMIN_PASSWORD must be at least 8 characters")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
