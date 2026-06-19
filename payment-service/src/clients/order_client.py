import httpx
from fastapi import HTTPException, status
from src.config import settings


class OrderClient:
    """
    HTTP client for communicating with order-service.
    Used by payment-service to update order status after payment result.
    This is the compensating transaction in the saga pattern.
    """

    def __init__(self, token: str):
        self.base_url = settings.ORDER_SERVICE_URL
        self.headers = {"Authorization": f"Bearer {token}"}

    async def get_order(self, order_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/orders/{order_id}",
                headers=self.headers,
                timeout=5.0,
            )
        if response.status_code == 404:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Order {order_id} not found")
        if response.status_code != 200:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Order service error")
        return response.json()

    async def confirm_order(self, order_id: str) -> None:
        """Called after successful payment — moves order to confirmed."""
        await self._update_status(order_id, "confirmed")

    async def cancel_order(self, order_id: str) -> None:
        """
        Compensating transaction — called when payment fails.
        Rolls back the order to cancelled so stock can be restocked.
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/orders/{order_id}/cancel",
                headers=self.headers,
                timeout=5.0,
            )
        if response.status_code not in (200, 400):
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Order cancellation failed")

    async def _update_status(self, order_id: str, new_status: str) -> None:
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"{self.base_url}/orders/{order_id}/status",
                json={"status": new_status},
                headers=self.headers,
                timeout=5.0,
            )
        if response.status_code != 200:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Order status update failed")
