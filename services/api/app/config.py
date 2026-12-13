"""Configuration for Relaydesk API."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://relaydesk:relaydesk_dev_password@localhost:5432/relaydesk"
    relaydesk_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    relaydesk_storage_dir: str = "/tmp/relaydesk-storage"
    session_ttl_hours: int = 72


settings = Settings()
