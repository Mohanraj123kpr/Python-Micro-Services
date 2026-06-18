from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from src.database import get_db
from src.core.dependencies import get_current_user_id
from src.services.product import ProductService
from src.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from src.schemas.stock import StockDeduct

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=List[ProductResponse])
async def list_products(
    category: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await ProductService(db).list_products(category=category, skip=skip, limit=limit)


@router.post("/", response_model=ProductResponse, status_code=201)
async def create_product(
    data: ProductCreate,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    return await ProductService(db).create_product(data, owner_id=user_id)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str, db: AsyncSession = Depends(get_db)):
    return await ProductService(db).get_product(product_id)


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    data: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    return await ProductService(db).update_product(product_id, data, requester_id=user_id)


@router.delete("/{product_id}", status_code=204)
async def delete_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    await ProductService(db).delete_product(product_id, requester_id=user_id)


@router.patch("/{product_id}/stock", response_model=ProductResponse)
async def deduct_stock(
    product_id: str,
    data: StockDeduct,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """Called by order-service to deduct stock when an order is placed."""
    return await ProductService(db).deduct_stock(product_id, data.quantity)
