from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    app_name: str = "AI_Translater API"
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/ai_translater",
        validation_alias="DATABASE_URL",
    )


settings = Settings()
