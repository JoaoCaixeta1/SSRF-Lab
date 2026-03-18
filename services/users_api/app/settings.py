from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", case_sensitive=False)

    # Database
    database_url: str = "postgresql://ssrf_user:ssrf_pass@db:5432/ssrf"

    # JWT
    jwt_secret_key: str = "dev-only-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # RabbitMQ
    rabbitmq_url: str = "amqp://admin:admin@rabbitmq:5672/"
    rabbitmq_exchange: str = "app.events"
    rabbitmq_routing_key: str = "audit"


settings = Settings()
