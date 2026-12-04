from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/config.py -> parents[3] is the repo root, where .env lives
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str
    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"

    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Optional LLM. "none" = template answers only (free, no key needed).
    llm_provider: str = "none"
    llm_api_key: str = ""
    llm_model: str = "claude-haiku-5-5"
    llm_timeout_seconds: int = 20

    # Google sign-in (the client ID is public, not a secret)
    google_client_id: str = ""

    # Supabase Storage for uploaded documents (service key is a SECRET, server-side only)
    supabase_url: str = ""
    supabase_service_key: str = ""
    supabase_bucket: str = "user-documents"

    # Basic in-memory rate limits (requests per minute)
    chat_rate_limit_per_minute: int = 10
    search_rate_limit_per_minute: int = 30

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
