"""
Created at: Oct 4, 2026
Last edited at: Oct 31, 2026
Purpose: Loads application settings and secrets from the .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database connection URL.
    database_url: str

    # Secret used to sign and verify JWT authentication tokens.
    jwt_secret_key: str

    # Algorithm used for signing JWT tokens.
    jwt_algorithm: str = "HS256"

    # Access tokens expire after 30 minutes.
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


# Creates one settings object for use throughout the application.
settings = Settings()