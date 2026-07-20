import json
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


def _connection():
    import pika

    credentials = pika.PlainCredentials(settings.rabbitmq_user, settings.rabbitmq_password)
    return pika.BlockingConnection(
        pika.ConnectionParameters(
            host=settings.rabbitmq_host,
            port=settings.rabbitmq_port,
            credentials=credentials,
        )
    )


def publish_user_created(user_id: str, pix_key: str) -> None:
    if not settings.rabbitmq_enabled:
        logger.info("user_created_event_skipped user_id=%s reason=messaging_disabled", user_id)
        return

    payload = json.dumps({"user_id": user_id, "pix_key": pix_key}).encode()
    with _connection() as connection:
        channel = connection.channel()
        channel.exchange_declare(
            exchange=settings.messaging_exchange,
            exchange_type="direct",
            durable=True,
        )
        channel.queue_declare(queue=settings.user_created_queue, durable=True)
        channel.queue_bind(
            queue=settings.user_created_queue,
            exchange=settings.messaging_exchange,
            routing_key=settings.user_created_routing_key,
        )
        channel.basic_publish(
            exchange=settings.messaging_exchange,
            routing_key=settings.user_created_routing_key,
            body=payload,
            properties=__import__("pika").BasicProperties(
                content_type="application/json",
                delivery_mode=2,
            ),
        )
    logger.info("user_created_event_published user_id=%s pix_key=%s", user_id, pix_key)
