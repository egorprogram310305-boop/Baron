"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for API, bot, scheduler and integrations."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Baron's Verdict 2.0"
    environment: str = "development"
    database_url: str = "postgresql+asyncpg://baron:baron@localhost:5432/baron"
    telegram_bot_token: str = ""
    admin_telegram_ids: list[int] = Field(default_factory=list)
    odds_api_key: str = ""
    odds_api_base_url: str = "https://api.the-odds-api.com/v4"
    odds_api_sport_key: str = "soccer_epl"
    min_odds: float = 1.50
    max_odds: float = 3.50
    min_value_edge: float = 0.05
    analysis_interval_minutes: int = 30
    stats_unit_stake: float = 1.0

    @field_validator("admin_telegram_ids", mode="before")
    @classmethod
    def parse_admin_ids(cls, value: str | list[int]) -> list[int]:
        """Parse comma-separated Telegram admin identifiers from `.env`."""
        if isinstance(value, list):
            return value
        if not value:
            return []
        return [int(item.strip()) for item in value.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
