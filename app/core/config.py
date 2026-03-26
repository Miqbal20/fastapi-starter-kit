from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "FastAPI Starter"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Database Engine Toggle: sqlite | postgresql
    DB_ENGINE: str = "sqlite"

    # SQLite Settings
    SQLITE_URL: str = "sqlite:///./dev.db"

    # PostgreSQL Settings
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"
    DB_USER: str = "postgres"
    DB_PASS: str = "password"
    DB_NAME: str = "fastapi_db"

    # PostgreSQL connection pool settings
    DB_POOL_SIZE: int = 20
    DB_POOL_PRE_PING: bool = True
    DB_POOL_RECYCLE: int = 1800
    DB_ECHO: bool = False

    @property
    def DATABASE_URL(self) -> str:
        if self.DB_ENGINE.lower() == "postgresql":
            return f"postgresql://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        return self.SQLITE_URL

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
