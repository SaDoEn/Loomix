from app.repositories.like_repository import LikeRepository
from app.schemas.like import LikeState


class LikeService:
    def __init__(self, likes: LikeRepository):
        self.likes = likes

    async def toggle(self, user_id: int, media_id: int) -> LikeState:
        existing = await self.likes.find(user_id, media_id)

        if existing:
            await self.likes.remove(existing)
        else:
            await self.likes.add(user_id, media_id)

        is_liked = existing is None
        likes_count = await self.likes.count(media_id)
        return LikeState(is_liked=is_liked, likes_count=likes_count)
