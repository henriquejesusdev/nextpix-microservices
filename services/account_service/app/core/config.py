from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./accounts.db"
    jwt_secret: str = "dev-secret"
    jwt_algorithm: str = "HS256"
    internal_api_key: str = "local-internal-key"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
