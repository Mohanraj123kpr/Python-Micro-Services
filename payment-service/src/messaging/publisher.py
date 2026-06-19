"""
Publishes notification events to the RabbitMQ 'notifications' fanout exchange.
Fire-and-forget — failures are logged but never raise so the main flow is unaffected.
"""
import json
import aio_pika
from src.config import settings

EXCHANGE_NAME = "notifications"


async def publish(event_type: str, user_id: str, reference_id: str) -> None:
    try:
        connection = await aio_pika.connect_robust(settings.RABBITMQ_URL, timeout=3)
        async with connection:
            channel = await connection.channel()
            exchange = await channel.declare_exchange(
                EXCHANGE_NAME, aio_pika.ExchangeType.FANOUT, durable=True
            )
            payload = json.dumps({
                "event_type": event_type,
                "user_id": user_id,
                "reference_id": reference_id,
            }).encode()
            await exchange.publish(
                aio_pika.Message(body=payload, delivery_mode=aio_pika.DeliveryMode.PERSISTENT),
                routing_key="",
            )
    except Exception as e:
        # Non-critical — notification failure must not break payment flow
        print(f"[publisher] Failed to publish '{event_type}': {e}")
