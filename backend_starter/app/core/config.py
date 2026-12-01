from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


# class Settings(BaseSettings):
#     app_name: str = "Curiosity API"
#     database_url: str = "sqlite:///./curiosity.db"
#     cors_origins: list[str] = ["http://localhost:3000"]

#     model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# # Create one shared settings instance
# settings = Settings()

BASE_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    app_name: str = "Curiosity Engine"
    database_url: str = f"sqlite:///{BASE_DIR}/curiosity.db"
    cors_origins: list[str] = ["http://localhost:5173"]

    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    openai_timeout_seconds = 30
    openai_max_retries= 2

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()