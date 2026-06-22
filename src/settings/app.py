from typing import Literal

import pendulum
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["dev", "prod", "test"]


class AppSettings(BaseSettings):
    """Main application settings, including logger configuration."""

    name: str
    environment: Environment
    region: str
    timezone: str
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = SettingsConfigDict(
        env_prefix="APP_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    @property
    def debug(self) -> bool:
        return self.environment == "dev"

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try:
            pendulum.Timezone(value)
        except Exception:
            raise ValueError(f"Invalid timezone: {value}")
        return value
