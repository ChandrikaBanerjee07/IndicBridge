"""Centralized application configuration, sourced from environment variables.

All configurable values must be read through Settings — never hardcode
connection strings, origins, or secrets elsewhere in the codebase.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/infrastructure/config/settings.py -> parents[3] is backend/.
# Anchored absolutely rather than the relative ".env" pydantic-settings
# would otherwise resolve against the process's CWD, which is not
# guaranteed to be backend/ (e.g. when started with `uvicorn --app-dir`).
BACKEND_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "IndicBridge"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    # Comma-separated list (see cors_origins_list below). Vite auto-increments
    # to 5174 when 5173 is already bound (e.g. a second dev server instance),
    # so both are allowed locally by default. In production, set CORS_ORIGINS
    # to the deployed Vercel URL(s) via an environment variable — never
    # hardcode a production origin here.
    cors_origins: str = "http://localhost:5173,http://localhost:5174"
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "indicbridge"
    log_level: str = "INFO"
    log_format: str = "json"  # "json" | "text" — text is easier to read locally
    rate_limit_per_minute: int = 60  # per-client-IP request budget across all /api routes

    model_config = SettingsConfigDict(
        env_file=BACKEND_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
