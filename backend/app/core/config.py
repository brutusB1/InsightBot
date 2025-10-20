from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings and configuration."""

    # LLM API Keys
    OPENAI_API_KEY: str
    ANTHROPIC_API_KEY: str

    # Database
    DATABASE_URL: str

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # CRM API Keys
    HUBSPOT_API_KEY: Optional[str] = None
    HUBSPOT_CLIENT_ID: Optional[str] = None
    HUBSPOT_CLIENT_SECRET: Optional[str] = None

    ATTIO_API_KEY: Optional[str] = None

    SALESFORCE_USERNAME: Optional[str] = None
    SALESFORCE_PASSWORD: Optional[str] = None
    SALESFORCE_SECURITY_TOKEN: Optional[str] = None

    # Email OAuth Credentials
    GMAIL_CLIENT_ID: Optional[str] = None
    GMAIL_CLIENT_SECRET: Optional[str] = None
    GMAIL_REDIRECT_URI: Optional[str] = None

    OUTLOOK_CLIENT_ID: Optional[str] = None
    OUTLOOK_CLIENT_SECRET: Optional[str] = None
    OUTLOOK_REDIRECT_URI: Optional[str] = None

    # Application Settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # LLM Settings
    DEFAULT_LLM_PROVIDER: str = "openai"  # openai or anthropic
    FALLBACK_LLM_PROVIDER: str = "anthropic"  # fallback if primary fails

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
