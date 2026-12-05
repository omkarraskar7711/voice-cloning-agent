"""
Application configuration loaded from environment variables / .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "AI Voice Calling Agent"
    app_version: str = "1.0.0"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///./voice_calling.db"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS – Sandesh's frontend origins
    allowed_origins: str = "http://localhost:3000,http://localhost:5173"

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    # AI Engine – Omkar
    ai_engine_base_url: str = "http://localhost:8001"
    ai_engine_api_key: str = "change_me_omkar_key"
    ai_engine_timeout: int = 30

    # Voice Engine – Sameer
    voice_engine_base_url: str = "http://localhost:8002"
    voice_engine_api_key: str = "change_me_sameer_key"
    voice_engine_timeout: int = 60

    # Calling behaviour
    mock_calls: bool = True
    max_retry_attempts: int = 3
    retry_delay_seconds: int = 300
    max_concurrent_calls: int = 5


settings = Settings()
