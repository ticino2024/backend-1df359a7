"""Application configuration management."""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    """Application settings."""

    # Application
    APP_NAME: str = "User Management API"
    VERSION: str = "1.0.0"
    ENV: str = Field(default="development", validation_alias="ENV")
    DEBUG: bool = Field(default=True, validation_alias="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    API_V1_PREFIX: str = Field(default="/api/v1", validation_alias="API_V1_PREFIX")

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/userdb",
        validation_alias="DATABASE_URL"
    )
    TEST_DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/userdb_test",
        validation_alias="TEST_DATABASE_URL"
    )

    # Redis
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        validation_alias="REDIS_URL"
    )

    # JWT
    SECRET_KEY: str = Field(
        default="your-secret-key-change-this-in-production",
        validation_alias="SECRET_KEY"
    )
    ALGORITHM: str = Field(default="HS256", validation_alias="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        validation_alias="ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7,
        validation_alias="REFRESH_TOKEN_EXPIRE_DAYS"
    )

    # Email
    SMTP_HOST: str = Field(default="smtp.gmail.com", validation_alias="SMTP_HOST")
    SMTP_PORT: int = Field(default=587, validation_alias="SMTP_PORT")
    SMTP_USERNAME: str = Field(default="", validation_alias="SMTP_USERNAME")
    SMTP_PASSWORD: str = Field(default="", validation_alias="SMTP_PASSWORD")
    SMTP_FROM_EMAIL: str = Field(
        default="noreply@example.com",
        validation_alias="SMTP_FROM_EMAIL"
    )

    # CORS
    ALLOWED_ORIGINS: str = Field(
        default="http://localhost:3000,http://localhost:8000",
        validation_alias="ALLOWED_ORIGINS"
    )
    ALLOWED_HOSTS: str = Field(
        default="localhost,127.0.0.1",
        validation_alias="ALLOWED_HOSTS"
    )

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = Field(
        default=True,
        validation_alias="RATE_LIMIT_ENABLED"
    )
    RATE_LIMIT_PER_MINUTE: int = Field(
        default=60,
        validation_alias="RATE_LIMIT_PER_MINUTE"
    )

    # Security
    ENCRYPTION_KEY: str = Field(
        default="your-encryption-key-change-this-in-production",
        validation_alias="ENCRYPTION_KEY"
    )

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"

    def get_allowed_origins(self) -> List[str]:
        """Get list of allowed origins for CORS."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    def get_allowed_hosts(self) -> List[str]:
        """Get list of allowed hosts."""
        return [host.strip() for host in self.ALLOWED_HOSTS.split(",")]

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        """Validate secret key is set in production."""
        if v == "your-secret-key-change-this-in-production":
            import warnings
            warnings.warn(
                "SECRET_KEY is using default value. Please change it in production!",
                stacklevel=2
            )
        return v


# Global settings instance
settings = Settings()
