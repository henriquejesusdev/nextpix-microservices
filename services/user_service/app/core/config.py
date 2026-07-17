from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./users.db"
    jwt_secret: str = "dev-secret"
    jwt_algorithm: str = "HS256"
    token_minutes: int = 60
    account_service_url: str = "http://localhost:8002"
    internal_api_key: str = "local-internal-key"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
