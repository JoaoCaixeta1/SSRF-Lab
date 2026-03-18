import json
import time
import pika

from app.db import Base, engine, SessionLocal
from app.models import AuditEvent
from app.settings import settings


Base.metadata.create_all(bind=engine)


def _connect_with_retry(max_wait_seconds: int = 60) -> pika.BlockingConnection:
    started = time.time()
    while True:
        try:
            return pika.BlockingConnection(pika.URLParameters(settings.rabbitmq_url))
        except pika.exceptions.AMQPConnectionError:
            if time.time() - started > max_wait_seconds:
                raise
            time.sleep(2)


def main() -> None:
    connection = _connect_with_retry()
    channel = connection.channel()
    channel.exchange_declare(
        exchange=settings.rabbitmq_exchange, exchange_type="direct", durable=True
    )
    channel.queue_declare(queue=settings.rabbitmq_queue, durable=True)
    channel.queue_bind(
        exchange=settings.rabbitmq_exchange,
        queue=settings.rabbitmq_queue,
        routing_key=settings.rabbitmq_routing_key,
    )

    def callback(ch, method, properties, body: bytes):
        payload = json.loads(body.decode("utf-8"))
        db = SessionLocal()
        try:
            event = AuditEvent(
                event_type=payload.get("event_type", "unknown"),
                actor_user_id=payload.get("actor_user_id"),
                target_user_id=payload.get("target_user_id"),
                details=payload.get("details") or {},
            )
            db.add(event)
            db.commit()
        finally:
            db.close()
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_qos(prefetch_count=10)
    channel.basic_consume(queue=settings.rabbitmq_queue, on_message_callback=callback)
    channel.start_consuming()


if __name__ == "__main__":
    main()

