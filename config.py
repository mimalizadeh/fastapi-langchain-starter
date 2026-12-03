from pydantic import SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "FastAPI - Langchain Starter Template"
    debug: bool = False

    # OpenAI Model Details
    openai_model_name: str = "gpt-4"
    openai_api_key: SecretStr = SecretStr("")
    openai_base_url: str = "https://api.openai.com/v1"

    temperature: float = 0.0
    max_retries: int = 3

    # Web search tool
    tavily_api_key: str = ""

    agent_prompt: str = ""

    @computed_field
    @property
    def debug_level(self) -> str:
        return "DEBUG" if self.debug else "INFO"


settings = Settings()
