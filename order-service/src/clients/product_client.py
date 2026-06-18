import httpx
from fastapi import HTTPException, status
from src.config import settings


class ProductClient:
    """
    HTTP client for communicating with product-service.
    Demonstrates synchronous inter-service communication (REST).
    """

    def __init__(self, token: str):
        self.base_url = settings.PRODUCT_SERVICE_URL
        # forward the user's token so product-service can auth stock deduction
        self.headers = {"Authorization": f"Bearer {token}"}

    async def get_product(self, product_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/products/{product_id}",
                headers=self.headers,
                timeout=5.0,
            )
        if response.status_code == 404:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product {product_id} not found")
        if response.status_code != 200:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Product service error")
        return response.json()

    async def deduct_stock(self, product_id: str, quantity: int) -> None:
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"{self.base_url}/products/{product_id}/stock",
                json={"quantity": quantity},
                headers=self.headers,
                timeout=5.0,
            )
        if response.status_code == 400:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=response.json().get("detail"))
        if response.status_code != 200:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Stock deduction failed")
