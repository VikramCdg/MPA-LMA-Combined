from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Default DB goes into ./data/360receptionist.db
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/360receptionist.db"
    REDIS_URL: str | None = None

    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"

    DEBUG: bool = True
    DEMO_MODE: bool = True
    OTP_ENABLED: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings instance so we don't re-read env on every import.
    """
    return Settings()
