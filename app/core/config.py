from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    OPENAI_API_KEY: str
    BOT_TOKEN: str
    REDIS_URL: str
    WEBHOOK_SECRET: str | None = None
    TEST_DATABASE_URL: str | None = None
    TAVILY_API_KEY: str | None = None
    ENVIRONMENT: str = "development"
    VERCEL_ENV: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
