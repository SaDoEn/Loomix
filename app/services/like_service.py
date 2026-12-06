from app.repositories.like_repository import LikeRepository
from app.schemas.like import LikeState
from app.repositories.media_repository import MediaRepository
from app.core.exceptions import MediaNotFound

class LikeService:
    def __init__(self, likes: LikeRepository, media: MediaRepository):
        self.likes = likes
        self.media = media

    async def toggle(self, user_id: int, media_id: int) -> LikeState:
        if await self.media.get(media_id) is None:
            raise MediaNotFound()
        existing = await self.likes.find(user_id, media_id)
        ...
