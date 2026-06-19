"""
RabbitMQ consumer for notification events.

Expected message format (JSON):
{
    "event_type": "order_placed" | "payment_completed" | "payment_failed" | "order_shipped" | "order_cancelled",
    "user_id": "<uuid>",
    "reference_id": "<order_id or payment_id>"
}

Other services publish to the "notifications" exchange (fanout).
"""
import json
import asyncio
import aio_pika
from aio_pika.abc import AbstractIncomingMessage
from src.config import settings
from src.database import AsyncSessionLocal
from src.services.notification import NotificationService
from src.models.notification import NotificationType, NotificationChannel

EXCHANGE_NAME = "notifications"
QUEUE_NAME = "notification-service"


async def handle_message(message: AbstractIncomingMessage) -> None:
    async with message.process():
        try:
            payload = json.loads(message.body.decode())
            event_type = NotificationType(payload["event_type"])
            user_id = payload["user_id"]
            reference_id = payload["reference_id"]

            async with AsyncSessionLocal() as db:
                service = NotificationService(db)
                # Send both email and SMS (mocked)
                for channel in (NotificationChannel.email, NotificationChannel.sms):
                    await service.send(
                        user_id=user_id,
                        event_type=event_type,
                        reference_id=reference_id,
                        channel=channel,
                    )

            print(f"[consumer] Processed event '{event_type}' for user {user_id}")

        except (KeyError, ValueError) as e:
            # Bad message — log and discard (don't requeue malformed messages)
            print(f"[consumer] Skipping malformed message: {e} | body: {message.body}")


async def start_consumer() -> None:
    """
    Connects to RabbitMQ and starts consuming notification events.
    Retries on connection failure with exponential backoff (up to 30s).
    """
    delay = 2
    while True:
        try:
            connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
            channel = await connection.channel()
            await channel.set_qos(prefetch_count=10)

            # Fanout exchange — any service can publish here
            exchange = await channel.declare_exchange(
                EXCHANGE_NAME, aio_pika.ExchangeType.FANOUT, durable=True
            )
            queue = await channel.declare_queue(QUEUE_NAME, durable=True)
            await queue.bind(exchange)

            await queue.consume(handle_message)
            print(f"[consumer] Listening on exchange '{EXCHANGE_NAME}' via queue '{QUEUE_NAME}'")
            delay = 2  # reset backoff on success
            await asyncio.Future()  # run forever

        except Exception as e:
            print(f"[consumer] RabbitMQ connection failed: {e}. Retrying in {delay}s...")
            await asyncio.sleep(delay)
            delay = min(delay * 2, 30)
