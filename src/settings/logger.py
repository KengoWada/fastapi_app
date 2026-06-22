from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

LOG_LEVELS = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
VALID_FILE_EXTENSIONS = (".log", ".jsonl")


class ConsoleLoggerSettings(BaseSettings):
    """Settings for the console logger configuration."""

    level: LOG_LEVELS | None = (
        None  # If not set, will fall back to the root logger level or INFO
    )
    serialize: bool = False

    model_config = SettingsConfigDict(
        env_prefix="LOGGER_CONSOLE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class FileLoggerSettings(BaseSettings):
    """Settings for the file logger configuration."""

    enable: bool = False
    level: LOG_LEVELS | None = (
        None  # If not set, will fall back to the root logger level or INFO
    )
    serialize: bool = True
    log_file: str = "logs/app.log"
    max_bytes: int = 10 * 1024 * 1024  # 10 MB
    backup_count: int = 5

    model_config = SettingsConfigDict(
        env_prefix="LOGGER_FILE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("log_file")
    def validate_log_file_path(cls, value: str) -> str:
        """Validate the log file path and ensure the directory exists."""
        value = value.strip()
        if not value:
            raise ValueError("Log file path cannot be empty.")

        if not value.endswith(VALID_FILE_EXTENSIONS):
            raise ValueError(
                f"Log file path must end with one of {VALID_FILE_EXTENSIONS}."
            )

        return value

    @model_validator(mode="after")
    def validate_log_file_extension(self) -> "FileLoggerSettings":
        """Validate the log file extension and adjust it based on the serialize setting."""

        if self.log_file.endswith(".log") and self.serialize:
            self.log_file = self.log_file.rsplit(".", 1)[0] + ".jsonl"

        file_path = Path(self.log_file)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        return self


class LoggerSettings(BaseSettings):
    """Settings for the logger configuration."""

    level: LOG_LEVELS = (
        "INFO"  # Fallback log level if not specified in console or file settings. Defaults to INFO if not provided.
    )
    console: ConsoleLoggerSettings = Field(default_factory=ConsoleLoggerSettings)
    file: FileLoggerSettings = Field(default_factory=FileLoggerSettings)
    otlp_enabled: bool = True

    model_config = SettingsConfigDict(
        env_prefix="LOGGER_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
