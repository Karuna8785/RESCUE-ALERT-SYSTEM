from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    APP_NAME: str = "AegisPulse — AI Emergency Detection & Smart Rescue Alert System"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    SECRET_KEY: str = "dev-only-local-secret-change-before-production-32chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'rescue_system.db').as_posix()}"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    VERIFICATION_COUNTDOWN_SECONDS: int = 15
    RATE_LIMIT_REQUESTS: int = 180
    RATE_LIMIT_WINDOW_SECONDS: int = 60

    SEED_ADMIN_EMAIL: str = "admin@aegispulse.dev"
    SEED_ADMIN_PASSWORD: str = "AdminRescue!2026"
    SEED_USER_EMAIL: str = "alex.morgan@aegispulse.dev"
    SEED_USER_PASSWORD: str = "UserRescue!2026"

    MODEL_ARTIFACT_DIR: Path = BASE_DIR / "app" / "ml" / "artifacts"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
