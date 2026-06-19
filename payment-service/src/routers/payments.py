from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from src.database import get_db
from src.core.dependencies import get_current_user_id, get_token
from src.services.payment import PaymentService
from src.schemas.payment import PaymentInitiate, PaymentResponse, RefundRequest

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/", response_model=PaymentResponse, status_code=201)
async def initiate_payment(
    data: PaymentInitiate,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await PaymentService(db, token).initiate_payment(data, user_id)


@router.get("/", response_model=List[PaymentResponse])
async def list_payments(
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await PaymentService(db, token).list_payments(user_id)


@router.get("/order/{order_id}", response_model=PaymentResponse)
async def get_payment_by_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await PaymentService(db, token).get_payment_by_order(order_id, user_id)


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await PaymentService(db, token).get_payment(payment_id, user_id)


@router.post("/{payment_id}/refund", response_model=PaymentResponse)
async def refund_payment(
    payment_id: str,
    data: RefundRequest = RefundRequest(),
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
    token: str = Depends(get_token),
):
    return await PaymentService(db, token).refund(payment_id, user_id)
