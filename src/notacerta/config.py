"""Application configuration using Pydantic Settings."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # Application
    app_name: str = "NotaCerta NF-e Validator"
    app_version: str = "0.1.0"
    debug: bool = False

    # Database
    database_url: str = "postgresql+asyncpg://notacerta:notacerta@localhost:5432/notacerta"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "nfe-xml"
    minio_secure: bool = False

    # Schema
    schema_path: Path = Path("schemas/nfe_v4.00.xsd")

    # Rule versioning
    default_rule_version: str = "1.60"

    # Webhook
    webhook_timeout_seconds: int = 30
    webhook_max_retries: int = 3

    # Observability
    otel_service_name: str = "notacerta"
    otel_exporter_otlp_endpoint: str = "http://localhost:4317"
    jaeger_agent_host: str = "localhost"
    jaeger_agent_port: int = 6831

    # Security
    api_key: str | None = None


settings = Settings()
