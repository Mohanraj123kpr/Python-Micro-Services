from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_db
from src.core.dependencies import get_current_user_id
from src.services.notification import NotificationService
from src.schemas.notification import NotificationResponse
from typing import List

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/", response_model=List[NotificationResponse])
async def list_notifications(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Returns all notifications for the authenticated user."""
    service = NotificationService(db)
    return await service.list_for_user(user_id)
