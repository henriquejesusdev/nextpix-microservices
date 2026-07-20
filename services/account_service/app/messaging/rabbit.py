import json
import logging
import threading

from app.core.config import settings
from app.core.database import SessionLocal
from app.services.account_service import AccountService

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


def _consume() -> None:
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

        def on_message(ch, method, _properties, body):
            payload = json.loads(body.decode())
            logger.info(
                "user_created_event_received user_id=%s pix_key=%s",
                payload["user_id"],
                payload["pix_key"],
            )
            db = SessionLocal()
            try:
                AccountService().create_from_user_event(
                    db,
                    payload["user_id"],
                    payload["pix_key"],
                )
                ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception:
                logger.exception("user_created_event_failed")
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            finally:
                db.close()

        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=settings.user_created_queue, on_message_callback=on_message)
        logger.info("user_created_consumer_started queue=%s", settings.user_created_queue)
        channel.start_consuming()


def start_user_created_consumer() -> None:
    if not settings.rabbitmq_enabled:
        logger.info("user_created_consumer_skipped reason=messaging_disabled")
        return
    thread = threading.Thread(target=_consume, daemon=True)
    thread.start()
