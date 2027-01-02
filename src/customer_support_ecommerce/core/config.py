"""Application settings loaded from environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed, validated configuration. Invalid values fail at startup."""

    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="APP_", extra="ignore"
    )

    app_name: str = "customer-support-copilot"
    env: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    llm_provider: Literal["fake", "anthropic", "huggingface"] = "fake"
    log_json: bool = True


@lru_cache
def get_settings() -> Settings:
    """Read the environment once and reuse the same Settings object."""
    return Settings()
