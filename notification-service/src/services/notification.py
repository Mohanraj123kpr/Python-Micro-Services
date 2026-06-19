from sqlalchemy.ext.asyncio import AsyncSession
from src.repositories.notification import NotificationRepository
from src.models.notification import NotificationType, NotificationChannel


# Message templates for each event type
_TEMPLATES: dict[NotificationType, tuple[str, str]] = {
    NotificationType.order_placed: (
        "Order Placed — #{ref}",
        "Your order #{ref} has been placed successfully. We'll notify you once it's confirmed.",
    ),
    NotificationType.payment_completed: (
        "Payment Confirmed — #{ref}",
        "Payment for order #{ref} was completed successfully. Your order is now confirmed.",
    ),
    NotificationType.payment_failed: (
        "Payment Failed — #{ref}",
        "Payment for order #{ref} failed. Please retry or use a different payment method.",
    ),
    NotificationType.order_shipped: (
        "Order Shipped — #{ref}",
        "Great news! Your order #{ref} has been shipped and is on its way.",
    ),
    NotificationType.order_cancelled: (
        "Order Cancelled — #{ref}",
        "Your order #{ref} has been cancelled. If you paid, a refund will be processed shortly.",
    ),
}


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.repo = NotificationRepository(db)

    async def send(
        self,
        user_id: str,
        event_type: NotificationType,
        reference_id: str,
        channel: NotificationChannel = NotificationChannel.email,
    ):
        subject_tpl, body_tpl = _TEMPLATES[event_type]
        subject = subject_tpl.replace("{ref}", reference_id[:8])
        body = body_tpl.replace("{ref}", reference_id[:8])

        # Mock delivery — in production this calls an email/SMS provider
        print(f"[{channel.upper()}] To user {user_id} | {subject}")
        print(f"  {body}")

        return await self.repo.create(
            user_id=user_id,
            type=event_type,
            channel=channel,
            subject=subject,
            body=body,
            reference_id=reference_id,
            sent=True,
        )

    async def list_for_user(self, user_id: str):
        return await self.repo.get_by_user(user_id)
