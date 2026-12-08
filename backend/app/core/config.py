from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    demo_mode: bool = True
    database_url: str = "postgresql+asyncpg://routelens:routelens@localhost:5432/routelens"
    session_secret: str = "development-only-change-me"
    frontend_origin: str = "http://localhost:3000"
    ripestat_base_url: str = "https://stat.ripe.net/data"
    ripestat_timeout_seconds: float = 8.0
    ripestat_cache_seconds: int = 300
    ai_provider: str = "none"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    collector_token: str = "development-collector-token"

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgres://"):
            return "postgresql+asyncpg://" + value.removeprefix("postgres://")
        if value.startswith("postgresql://"):
            return "postgresql+asyncpg://" + value.removeprefix("postgresql://")
        return value

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
