""" Module: config
    Description: Application configuration using Pydantic Settings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """ Stores and validates application configuration. """

    API_KEYS: list[str]
    COURIER_TIMEOUT_SECONDS: float = 5.0
    WEBHOOK_SECRET: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
