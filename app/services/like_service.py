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
        if existing:
            await self.likes.remove(existing)
            is_liked = False
        else:
            await self.likes.add(user_id, media_id)
            is_liked = True

        likes_count = await self.likes.count(media_id)
        return LikeState(is_liked=is_liked, likes_count=likes_count)