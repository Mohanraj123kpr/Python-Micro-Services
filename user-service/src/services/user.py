from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.repositories.user import UserRepository
from src.schemas.user import UserUpdate
from src.models.user import User


class UserService:
    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    async def get_profile(self, user_id: str) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user

    async def update_profile(self, user: User, data: UserUpdate) -> User:
        updates = data.model_dump(exclude_none=True)
        if not updates:
            return user

        if "username" in updates:
            existing = await self.repo.get_by_username(updates["username"])
            if existing and existing.id != user.id:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

        return await self.repo.update(user, **updates)

    async def deactivate(self, user: User) -> None:
        await self.repo.update(user, is_active=False)
