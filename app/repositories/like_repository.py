from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interactions import Like


class LikeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find(self, user_id: int, media_id: int) -> Like | None:
        result = await self.db.execute(
            select(Like).where(Like.user_id == user_id, Like.media_id == media_id)
        )
        return result.scalar_one_or_none()

    async def add(self, user_id: int, media_id: int) -> None:
        self.db.add(Like(user_id=user_id, media_id=media_id))
        await self.db.commit()

    async def remove(self, like: Like) -> None:
        await self.db.delete(like)
        await self.db.commit()

    async def count(self, media_id: int) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(Like).where(Like.media_id == media_id)
        )
        return result.scalar() or 0
