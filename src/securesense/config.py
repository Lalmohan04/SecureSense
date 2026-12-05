from pydantic import Field
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SecureSense API"
    app_env: str = "development"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    dashboard_api_url: str = "http://127.0.0.1:8000"
    log_level: str = "INFO"
    database_url: str = "sqlite:///./securesense.db"
    crypto_backend: str = "unconfigured"

    # Hex-encoded 16-byte key; configure through ASCON_KEY_HEX.
    # Do not place a real key in source control.
    crypto_key_hex: str | None = Field(
    default=None,
    validation_alias="ASCON_KEY_HEX",
)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
