from app.repositories.like_repository import LikeRepository
from app.schemas.like import LikeState
from app.services.media_access import MediaAccess


class LikeService:
    def __init__(self, likes: LikeRepository, access: MediaAccess):
        self.likes = likes
        self.access = access

    async def toggle(self, user_id: int, media_id: int) -> LikeState:
        await self.access.get_viewable(media_id, user_id)

        existing = await self.likes.find(user_id, media_id)
        if existing:
            await self.likes.remove(existing)
            is_liked = False
        else:
            await self.likes.add(user_id, media_id)
            is_liked = True

        likes_count = await self.likes.count(media_id)
        return LikeState(is_liked=is_liked, likes_count=likes_count)
