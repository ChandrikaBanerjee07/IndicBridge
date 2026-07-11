"""Configuration for the benchmark module (Modules 7 & 8).

Google Translate comparison (Module 7) is genuinely optional, matching the
spec: it only runs if `GOOGLE_TRANSLATE_API_KEY` is set in the environment.
No key ships with this project — without one, `compare.py` reports that side
of the comparison as unavailable rather than fabricating a result.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.infrastructure.config.settings import BACKEND_ROOT


class BenchmarkSettings(BaseSettings):
    google_translate_api_key: str | None = Field(default=None, validation_alias="GOOGLE_TRANSLATE_API_KEY")

    model_config = SettingsConfigDict(
        env_prefix="BENCHMARK_", env_file=BACKEND_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )


@lru_cache
def get_benchmark_settings() -> BenchmarkSettings:
    return BenchmarkSettings()
