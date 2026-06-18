from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from src.database import get_db
from src.core.dependencies import get_current_user_id, get_token
from src.services.order import OrderService
from src.schemas.order import OrderCreate, OrderResponse, OrderStatusUpdate

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderResponse, status_code=201)
async def create_order(
    data: OrderCreate,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await OrderService(db, token).create_order(data, user_id)


@router.get("/", response_model=List[OrderResponse])
async def list_orders(
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await OrderService(db, token).list_orders(user_id)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await OrderService(db, token).get_order(order_id, user_id)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await OrderService(db, token).cancel_order(order_id, user_id)


@router.patch("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: str,
    data: OrderStatusUpdate,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    # In a real system, this would be restricted to admin/internal calls only
    return await OrderService(db, token).update_status(order_id, data.status)
