"""
RegSentry — Configuration
Loads settings from environment variables.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "RegSentry"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/regsentry"
    DATABASE_URL_SYNC: str = "postgresql://postgres:postgres@localhost:5432/regsentry"

    # JWT Auth
    SECRET_KEY: str = "change-me-in-production-use-a-real-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Resend Email
    RESEND_API_KEY: Optional[str] = None
    FROM_EMAIL: str = "RegSentry <alerts@regsentry.com>"

    # Frontend URL (for email links)
    FRONTEND_URL: str = "http://localhost:3000"

    # Trial
    TRIAL_DAYS: int = 30

    # Scheduler
    POLL_INTERVAL_HOURS: int = 24

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
