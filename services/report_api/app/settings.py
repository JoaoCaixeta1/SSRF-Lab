from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", case_sensitive=False)

    # SSRF lab mode: "vulnerable" or "fixed"
    ssrf_mode: str = "vulnerable"
    ssrf_allowed_hosts: str = "example.com,httpbin.org"
    http_timeout_seconds: float = 5.0

    # RabbitMQ (to emit audit events)
    rabbitmq_url: str = "amqp://admin:admin@rabbitmq:5672/"
    rabbitmq_exchange: str = "app.events"
    rabbitmq_routing_key: str = "audit"


settings = Settings()
