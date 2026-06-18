from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import List
from decimal import Decimal
from src.models.order import OrderStatus


class OrderItemRequest(BaseModel):
    product_id: str
    quantity: int

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Quantity must be at least 1")
        return v


class OrderCreate(BaseModel):
    items: List[OrderItemRequest]

    @field_validator("items")
    @classmethod
    def validate_items(cls, v: List[OrderItemRequest]) -> List[OrderItemRequest]:
        if not v:
            raise ValueError("Order must have at least one item")
        return v


class OrderItemResponse(BaseModel):
    id: str
    product_id: str
    product_name: str
    quantity: int
    unit_price: Decimal

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: str
    user_id: str
    status: OrderStatus
    total_amount: Decimal
    items: List[OrderItemResponse]
    created_at: datetime

    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
