import uuid
import random
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.repositories.payment import PaymentRepository
from src.models.payment import PaymentStatus, PaymentMethod
from src.schemas.payment import PaymentInitiate
from src.clients.order_client import OrderClient
from src.messaging.publisher import publish


def _mock_gateway(method: PaymentMethod, amount: float) -> tuple[bool, str]:
    """
    Simulates a payment gateway response.
    90% success rate — lets you observe both success and failure saga paths.
    Returns (success, transaction_id_or_reason).
    """
    if random.random() < 0.9:
        return True, f"TXN-{uuid.uuid4().hex[:12].upper()}"
    return False, "Payment declined by gateway (mock)"


class PaymentService:
    def __init__(self, db: AsyncSession, token: str):
        self.repo = PaymentRepository(db)
        self.order_client = OrderClient(token)

    async def initiate_payment(self, data: PaymentInitiate, user_id: str):
        # 1. Prevent duplicate payments for the same order
        existing = await self.repo.get_by_order_id(data.order_id)
        if existing:
            if existing.status == PaymentStatus.completed:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order already paid")
            if existing.status == PaymentStatus.pending:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Payment already in progress")

        # 2. Fetch order from order-service to get amount and verify ownership
        order = await self.order_client.get_order(data.order_id)

        if order["user_id"] != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your order")

        if order["status"] != "pending":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Order is in '{order['status']}' status, cannot process payment",
            )

        # 3. Create payment record in pending state
        payment = await self.repo.create(
            order_id=data.order_id,
            user_id=user_id,
            amount=order["total_amount"],
            method=data.method,
            status=PaymentStatus.pending,
        )

        # 4. Call mock payment gateway
        success, result = _mock_gateway(data.method, float(order["total_amount"]))

        # 5. Saga — update payment + compensate order accordingly
        if success:
            payment = await self.repo.update(
                payment,
                status=PaymentStatus.completed,
                transaction_id=result,
            )
            # Saga step: confirm order on success
            await self.order_client.confirm_order(data.order_id)
            await publish("payment_completed", user_id, payment.id)
        else:
            payment = await self.repo.update(
                payment,
                status=PaymentStatus.failed,
                failure_reason=result,
            )
            # Saga compensating transaction: cancel order on failure
            await self.order_client.cancel_order(data.order_id)
            await publish("payment_failed", user_id, payment.id)

        return payment

    async def get_payment(self, payment_id: str, user_id: str):
        payment = await self.repo.get_by_id(payment_id)
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
        if payment.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your payment")
        return payment

    async def get_payment_by_order(self, order_id: str, user_id: str):
        payment = await self.repo.get_by_order_id(order_id)
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No payment found for this order")
        if payment.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your payment")
        return payment

    async def list_payments(self, user_id: str):
        return await self.repo.get_by_user(user_id)

    async def refund(self, payment_id: str, user_id: str):
        payment = await self.get_payment(payment_id, user_id)

        if payment.status != PaymentStatus.completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot refund payment in '{payment.status}' status",
            )

        # Compensating transaction: cancel the order on refund
        await self.order_client.cancel_order(payment.order_id)
        result = await self.repo.update(payment, status=PaymentStatus.refunded)
        await publish("order_cancelled", user_id, payment.order_id)
        return result
