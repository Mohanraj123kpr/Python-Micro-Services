from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal
from src.models.payment import PaymentStatus, PaymentMethod


class PaymentInitiate(BaseModel):
    order_id: str
    method: PaymentMethod


class PaymentResponse(BaseModel):
    id: str
    order_id: str
    user_id: str
    amount: Decimal
    method: PaymentMethod
    status: PaymentStatus
    transaction_id: Optional[str]
    failure_reason: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class RefundRequest(BaseModel):
    reason: Optional[str] = None
