"""
Application Configuration.
Loads settings from environment variables matching Section 16.6 of MASTER.md.
"""

from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    APP_ENV: str = "local"
    APP_URL: str = "http://localhost:3000"
    API_URL: str = "http://localhost:8000"
    NEXT_PUBLIC_APP_NAME: str = "7teen ITC Follow-up Portal"
    DRY_RUN: bool = True
    LOG_LEVEL: str = "info"
    SENTRY_DSN: str = ""

    # Database & Supabase
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/seventeen_itc"
    SUPABASE_URL: str = "http://localhost:54321"
    SUPABASE_ANON_KEY: str = "test-anon-key"
    SUPABASE_SERVICE_ROLE_KEY: str = "test-service-role-key"
    SUPABASE_JWT_SECRET: str = "test-jwt-secret-min-32-chars-length-123456"

    # Redis and jobs
    REDIS_URL: str = "redis://localhost:6379/0"
    WORKER_CONCURRENCY: int = 10
    DISPATCH_INTERVAL_SECONDS: int = 30

    # Email
    EMAIL_PROVIDER: str = "resend"
    RESEND_API_KEY: str = "re_test_key"
    AWS_SES_REGION: str = "ap-south-1"
    AWS_SES_ACCESS_KEY_ID: str = ""
    AWS_SES_SECRET_ACCESS_KEY: str = ""
    EMAIL_FROM_DOMAIN: str = "followup.7teen.in"
    EMAIL_INBOUND_DOMAIN: str = "inbound.7teen.in"
    EMAIL_WEBHOOK_SECRET: str = "test-email-webhook-secret"

    # WhatsApp
    WA_PROVIDER: str = "bsp_mock"
    WA_BSP_API_KEY: str = "test-bsp-api-key"
    WA_PHONE_NUMBER_ID: str = "100000000000001"
    WA_BUSINESS_ACCOUNT_ID: str = "200000000000001"
    WA_WEBHOOK_SECRET: str = "test-wa-webhook-secret"
    WA_VERIFY_TOKEN: str = "test-wa-verify-token"

    # Voice
    VOICE_PROVIDER: str = "voice_mock"
    VOICE_API_KEY: str = "test-voice-api-key"
    VOICE_CALLER_ID: str = "+918000000000"
    VOICE_WEBHOOK_SECRET: str = "test-voice-webhook-secret"

    # AI
    LLM_PROVIDER: str = "anthropic"
    LLM_API_KEY: str = "test-llm-api-key"
    LLM_MODEL_FAST: str = "claude-3-5-haiku-latest"
    LLM_MODEL_STRONG: str = "claude-3-5-sonnet-latest"
    STT_PROVIDER: str = "whisper_mock"
    STT_API_KEY: str = "test-stt-api-key"

    # Security
    ENCRYPTION_KEY_ID: str = "local-dummy-key-id"
    TOKEN_SIGNING_SECRET: str = "local-token-signing-secret-key-32-bytes!"
    CORS_ORIGINS: List[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )
    ADMIN_2FA_REQUIRED: bool = False

    # Limits and switches
    DEFAULT_PLAN: str = "growth"
    GLOBAL_MESSAGING_PAUSED: bool = False


settings = Settings()
