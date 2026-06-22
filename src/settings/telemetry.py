from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseTelemetrySettings(BaseSettings):
    """Base configuration for telemetry settings."""

    enabled: bool = False
    endpoint: str | None = None
    insecure: bool = False

    @model_validator(mode="after")
    def validate_enabled_requires_endpoint(self):
        if self.enabled and self.endpoint is None:
            raise ValueError("Endpoint is required when telemetry is enabled")

        return self


class MetricsSettings(BaseTelemetrySettings):
    """Configuration for metrics."""

    export_interval: float = (
        5000.0  # in milliseconds, this is very aggressive for production but good for testing
    )
    export_timeout: float = 10000.0  # in milliseconds

    model_config = SettingsConfigDict(
        env_prefix="METRICS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class TracesSettings(BaseTelemetrySettings):
    """Configuration for tracing."""

    console_exporter: bool = True
    max_queue_size: int = 2048
    schedule_delay: int = (
        5000  # in milliseconds, this is very aggressive for production but good for testing
    )
    max_export_batch_size: int = 512

    model_config = SettingsConfigDict(
        env_prefix="TRACING_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class OTLPLoggingSettings(BaseTelemetrySettings):
    """Configuration for logging."""

    model_config = SettingsConfigDict(
        env_prefix="OTLP_LOGGING_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class TelemetrySettings(BaseSettings):
    """Configuration for telemetry."""

    enabled: bool = True
    metrics: "MetricsSettings" = Field(default_factory=MetricsSettings)
    tracing: "TracesSettings" = Field(default_factory=TracesSettings)
    otlp_logging: "OTLPLoggingSettings" = Field(default_factory=OTLPLoggingSettings)

    model_config = SettingsConfigDict(
        env_prefix="TELEMETRY_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
