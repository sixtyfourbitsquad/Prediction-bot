from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "Yaarwin AI Ecosystem"
    ENVIRONMENT: str = "development"
    API_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "change_me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    DATABASE_URL: str = "sqlite:///./prediction.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    USE_REDIS: bool = False
    TELEGRAM_WEBHOOK_BASE_URL: str = ""
    DEFAULT_TIMEZONE: str = "Asia/Kolkata"
    ADMIN_DEFAULT_USERNAME: str = "admin"
    ADMIN_DEFAULT_PASSWORD: str = "ChangeStrongPass123!"
    LOG_LEVEL: str = "INFO"
    RATE_LIMIT: str = "120/minute"


@lru_cache
def get_settings() -> Settings:
    return Settings()
