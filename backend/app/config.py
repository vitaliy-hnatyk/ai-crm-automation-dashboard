from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./crm.db"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "dev_secret_change_me"
    access_token_expire_minutes: int = 1440
    ai_api_key: str | None = None
    ai_model: str = "mock-crm-ai"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
