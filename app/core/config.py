from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "FastAPI Starter"
    APP_ENV: str = "development"
    DEBUG: bool = False
    # JSON list in the environment, e.g. ["http://localhost:3000"]
    CORS_ORIGINS: list[str] = []

    # Required, at least 32 characters: openssl rand -hex 32
    JWT_SECRET: SecretStr = Field(min_length=32)
    JWT_ISSUER: str = "fastapi-starter"
    JWT_AUDIENCE: str = "fastapi-starter-api"
    ACCESS_TOKEN_MINUTES: int = 15
    REFRESH_TOKEN_DAYS: int = 7

    LOGIN_MAX_ATTEMPTS: int = 5
    LOGIN_MAX_ATTEMPTS_PER_IP: int = 20
    REGISTER_MAX_ATTEMPTS_PER_IP: int = 10
    LOGIN_WINDOW_MINUTES: int = 15
    LOGIN_LOCK_MINUTES: int = 15

    # Empty disables the log file (stdout only).
    LOG_FILE: str = "logs/app.log"
    LOG_MAX_BYTES: int = 10_000_000
    LOG_BACKUP_COUNT: int = 5

    DB_ENGINE: Literal["sqlite", "postgresql"] = "sqlite"
    SQLITE_URL: str = "sqlite:///./dev.db"

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "postgres"
    DB_PASS: SecretStr = SecretStr("")
    DB_NAME: str = "fastapi_db"

    DB_POOL_SIZE: int = 20
    DB_POOL_PRE_PING: bool = True
    DB_POOL_RECYCLE: int = 1800
    DB_ECHO: bool = False

    @property
    def database_url(self) -> str | URL:
        if self.DB_ENGINE == "sqlite":
            return self.SQLITE_URL
        return URL.create(
            "postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASS.get_secret_value(),
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
