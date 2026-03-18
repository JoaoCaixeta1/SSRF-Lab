from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", case_sensitive=False)

    database_url: str = "postgresql://ssrf_user:ssrf_pass@db:5432/ssrf"

    rabbitmq_url: str = "amqp://admin:admin@rabbitmq:5672/"
    rabbitmq_exchange: str = "app.events"
    rabbitmq_queue: str = "audit.events"
    rabbitmq_routing_key: str = "audit"


settings = Settings()
