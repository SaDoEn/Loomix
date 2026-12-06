from sqlalchemy.ext.asyncio import AsyncSession

from app.models.media import Media


class MediaRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, media_id: int) -> Media | None:
        return await self.db.get(Media, media_id)