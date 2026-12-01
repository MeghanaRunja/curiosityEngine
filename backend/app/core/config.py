from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ (this file is backend/app/core/config.py)
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "Curiosity Engine"
    database_url: str = f"sqlite:///{BASE_DIR}/curiosity.db"
    cors_origins: list[str] = ["http://localhost:5173"]
    log_level: str = "INFO"

    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    openai_timeout_seconds: float = 30.0
    openai_max_retries: int = 2

    # Anchored to backend/ so the .env file is found wherever you launch from.
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
