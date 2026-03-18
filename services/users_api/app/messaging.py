import json
import pika

from app.settings import settings


def publish_audit_event(message: dict) -> None:
    params = pika.URLParameters(settings.rabbitmq_url)
    connection = pika.BlockingConnection(params)
    try:
        channel = connection.channel()
        channel.exchange_declare(
            exchange=settings.rabbitmq_exchange, exchange_type="direct", durable=True
        )
        channel.basic_publish(
            exchange=settings.rabbitmq_exchange,
            routing_key=settings.rabbitmq_routing_key,
            body=json.dumps(message).encode("utf-8"),
            properties=pika.BasicProperties(content_type="application/json"),
        )
    finally:
        connection.close()
