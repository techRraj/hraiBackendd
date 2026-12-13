# backend/app/core/config.py
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "HR AI Management"
    ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    SECRET_KEY: str = "change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    CORS_ORIGINS: str = "http://localhost:5173,https://hrmsai-mocha.vercel.app"
    DATABASE_URL: str = "sqlite:///./hr.db"

    FIRST_ADMIN_EMAIL: str = "admin@hr.local"
    FIRST_ADMIN_PASSWORD: str = "Admin@12345"

    # AI / RAG Configuration
    OPENAI_API_KEY: str | None = None          # Keep for backward compatibility
    OPENROUTER_API_KEY: str | None = None      # Primary key for OpenRouter
    OPENAI_CHAT_MODEL: str = "meta-llama/llama-3-8b-instruct:free"
    OPENAI_EMBED_MODEL: str = "text-embedding-3-small"
    
    PINECONE_API_KEY: str | None = None
    PINECONE_INDEX: str = "hr-policies"
    EMBEDDING_PROVIDER: str = "auto"
    ST_EMBED_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Email
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM: str = "noreply@hr.local"
    SMTP_USE_TLS: bool = True
    SENDGRID_API_KEY: str | None = None
    EMAIL_FROM: str = "noreply@hr.local"

    APP_PUBLIC_URL: str = "https://hrmsai-mocha.vercel.app"

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    # ✅ FIXED: Added @property decorator so it works as settings.effective_ai_key
    @property
    def effective_ai_key(self) -> str | None:
        """Prioritize OpenRouter key, fallback to OpenAI key."""
        return self.OPENROUTER_API_KEY or self.OPENAI_API_KEY


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()