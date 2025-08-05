import base64
import json
from enum import Enum

from google.auth import load_credentials_from_dict
from google.auth.credentials import Credentials
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class TaskQueue(Enum):
    STANDARD = "standard-gemini-task-queue"
    BATCH = "batch-gemini-task-queue"


class Settings(BaseSettings):
    """
    Environment variables and settings for the temporal-worker application to run.

    Attributes:
        GEMINI_API_KEY: Google Gemini API key
        TEMPORAL_API_KEY: Temporal API key for workflow management
        TEMPORAL_NAMESPACE: Temporal namespace for workflow management
        TEMPORAL_HOST: Temporal host for workflow management
        VERTEX_AI_CREDENTIALS: Vertex AI credentials (base64 encoded JSON credentials file)
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # API Keys
    GEMINI_API_KEY: SecretStr = Field(
        description="Google Gemini API key",
    )

    # Temporal Settings
    TEMPORAL_API_KEY: SecretStr = Field(
        description="Temporal API key for workflow management",
    )
    TEMPORAL_NAMESPACE: str = Field(
        description="Temporal namespace for workflow management",
    )
    TEMPORAL_HOST: str = Field(
        description="Temporal host for workflow management",
    )

    # Vertex AI Settings
    VERTEX_AI_CREDENTIALS: SecretStr = Field(
        description="Vertex AI credentials",
    )

    # Valkey settings
    CACHE_HOST: str = Field(
        description="Valkey cache host",
    )
    CACHE_PORT: int = Field(
        description="Valkey cache port",
    )
    CACHE_AUTH_TOKEN: SecretStr = Field(
        description="Valkey cache auth token",
    )

    @property
    def vertex_ai_credentials(self) -> Credentials:
        """
        Load Vertex AI credentials from base64 encoded JSON credentials file.

        Returns:
            tuple[Credentials | None, str | None]: Vertex AI credentials and project ID
        """
        credentials, _ = load_credentials_from_dict(  # type: ignore
            info=json.loads(
                base64.b64decode(self.VERTEX_AI_CREDENTIALS.get_secret_value()).decode(
                    "utf-8"
                )
            ),
        )
        return credentials


env = Settings()  # type: ignore
