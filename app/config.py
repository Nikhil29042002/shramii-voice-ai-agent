from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SHRAMII | VOICE AI OPERATIONS"
    database_url: str = "sqlite:///./shramii.db"
    mongo_uri: str | None = None
    mongo_database: str = "shramii"
    gemini_api_key: str | None = None
    groq_api_key: str | None = None
    langchain_tracing_v2: bool = False
    langchain_api_key: str | None = None
    langchain_project: str = "shramii-voice-ai-agent"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
