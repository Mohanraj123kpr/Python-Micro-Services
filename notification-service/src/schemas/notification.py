from pydantic import BaseModel
from datetime import datetime
from src.models.notification import NotificationType, NotificationChannel


class NotificationResponse(BaseModel):
    id: str
    user_id: str
    type: NotificationType
    channel: NotificationChannel
    subject: str
    body: str
    reference_id: str | None
    sent: bool
    created_at: datetime

    model_config = {"from_attributes": True}
