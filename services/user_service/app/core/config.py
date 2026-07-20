from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./users.db"
    jwt_secret: str = "dev-secret"
    jwt_algorithm: str = "HS256"
    token_minutes: int = 60
    internal_api_key: str = "local-internal-key"
    rabbitmq_enabled: bool = False
    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672
    rabbitmq_user: str = "guest"
    rabbitmq_password: str = "guest"
    messaging_exchange: str = "nextpix.events"
    user_created_queue: str = "account.user-created"
    user_created_routing_key: str = "user.created"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
