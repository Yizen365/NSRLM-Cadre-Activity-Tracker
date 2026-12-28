from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "NSRLM Cadre Activity Tracker"
    environment: str = "development"
    debug: bool = True

    supabase_url: SecretStr
    supabase_database_url: SecretStr
    supabase_secret_key: SecretStr


@lru_cache
def get_settings() -> Settings:
    return Settings()