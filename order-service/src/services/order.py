from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from src.repositories.order import OrderRepository
from src.models.order import OrderItem, OrderStatus
from src.schemas.order import OrderCreate
from src.clients.product_client import ProductClient
from src.messaging.publisher import publish


class OrderService:
    def __init__(self, db: AsyncSession, token: str):
        self.repo = OrderRepository(db)
        self.db = db
        self.product_client = ProductClient(token)

    async def create_order(self, data: OrderCreate, user_id: str):
        # 1. Validate all products and calculate total
        resolved_items = []
        total = Decimal("0")

        for item in data.items:
            product = await self.product_client.get_product(item.product_id)

            if not product.get("is_active"):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product '{product['name']}' is not available",
                )
            if product["stock"] < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for '{product['name']}' (available: {product['stock']})",
                )

            unit_price = Decimal(str(product["price"]))
            total += unit_price * item.quantity
            resolved_items.append({
                "product_id": item.product_id,
                "product_name": product["name"],
                "quantity": item.quantity,
                "unit_price": unit_price,
            })

        # 2. Create order + items in one transaction
        order = await self.repo.create(user_id=user_id, total_amount=total)

        for item_data in resolved_items:
            order_item = OrderItem(order_id=order.id, **item_data)
            self.db.add(order_item)

        # 3. Deduct stock from product-service
        for item in data.items:
            await self.product_client.deduct_stock(item.product_id, item.quantity)

        await self.repo.commit()
        await self.repo.refresh(order)

        # reload with items
        order = await self.repo.get_by_id(order.id)

        # Notify — fire and forget
        await publish("order_placed", user_id, order.id)

        return order

    async def get_order(self, order_id: str, user_id: str):
        order = await self.repo.get_by_id(order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        if order.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your order")
        return order

    async def list_orders(self, user_id: str):
        return await self.repo.get_by_user(user_id)

    async def cancel_order(self, order_id: str, user_id: str):
        order = await self.get_order(order_id, user_id)
        if order.status not in (OrderStatus.pending, OrderStatus.confirmed):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel order in '{order.status}' status",
            )
        result = await self.repo.update_status(order, OrderStatus.cancelled)
        await publish("order_cancelled", user_id, order_id)
        return result

    async def update_status(self, order_id: str, new_status: OrderStatus):
        order = await self.repo.get_by_id(order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        result = await self.repo.update_status(order, new_status)
        # Notify when order is shipped
        if new_status == OrderStatus.shipped:
            await publish("order_shipped", order.user_id, order_id)
        return result
