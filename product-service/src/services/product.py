from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from src.repositories.product import ProductRepository
from src.schemas.product import ProductCreate, ProductUpdate
from src.models.product import Product


class ProductService:
    def __init__(self, db: AsyncSession):
        self.repo = ProductRepository(db)

    async def create_product(self, data: ProductCreate, owner_id: str) -> Product:
        return await self.repo.create(
            name=data.name,
            description=data.description,
            price=data.price,
            stock=data.stock,
            category=data.category,
            owner_id=owner_id,
        )

    async def get_product(self, product_id: str) -> Product:
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return product

    async def list_products(self, category: Optional[str] = None, skip: int = 0, limit: int = 20) -> List[Product]:
        return await self.repo.get_all(category=category, skip=skip, limit=limit)

    async def update_product(self, product_id: str, data: ProductUpdate, requester_id: str) -> Product:
        product = await self.get_product(product_id)
        if product.owner_id != requester_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your product")
        updates = data.model_dump(exclude_none=True)
        return await self.repo.update(product, **updates)

    async def delete_product(self, product_id: str, requester_id: str) -> None:
        product = await self.get_product(product_id)
        if product.owner_id != requester_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your product")
        await self.repo.delete(product)

    async def deduct_stock(self, product_id: str, quantity: int) -> Product:
        product = await self.get_product(product_id)
        if product.stock < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock (available: {product.stock})",
            )
        return await self.repo.update(product, stock=product.stock - quantity)
