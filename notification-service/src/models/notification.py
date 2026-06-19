import uuid
import enum
from datetime import datetime
from sqlalchemy import String, DateTime, Text, Enum as SAEnum, func
from sqlalchemy.orm import Mapped, mapped_column
from src.database import Base


class NotificationType(str, enum.Enum):
    order_placed = "order_placed"
    payment_completed = "payment_completed"
    payment_failed = "payment_failed"
    order_shipped = "order_shipped"
    order_cancelled = "order_cancelled"


class NotificationChannel(str, enum.Enum):
    email = "email"
    sms = "sms"


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    type: Mapped[NotificationType] = mapped_column(SAEnum(NotificationType), nullable=False)
    channel: Mapped[NotificationChannel] = mapped_column(SAEnum(NotificationChannel), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    # reference to the entity that triggered this notification (order_id, payment_id, etc.)
    reference_id: Mapped[str] = mapped_column(String, nullable=True)
    sent: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
