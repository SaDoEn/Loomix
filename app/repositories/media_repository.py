from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.media import Media


class MediaRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, media_id: int) -> Media | None:
        return await self.db.get(Media, media_id)

    async def save(self) -> None:
        await self.db.commit()

    async def list_posts(self, owner_id: int) -> list[Media]:
        result = await self.db.execute(
            select(Media)
            .where(Media.owner_id == owner_id, Media.is_avatar.is_not(True))
            .order_by(Media.created_at.desc())
        )
        return list(result.scalars())
