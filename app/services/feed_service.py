from app.models.media import Media
from app.repositories.circle_repository import CircleRepository
from app.repositories.feed_repository import FeedRepository


class FeedService:
    def __init__(self, feed: FeedRepository, circle: CircleRepository):
        self.feed = feed
        self.circle = circle

    async def page(self, viewer_id: int, before_id: int | None, limit: int) -> list[Media]:
        following = await self.feed.following_ids(viewer_id)
        added_me = await self.circle.owner_ids(viewer_id)
        posts = await self.feed.list_posts(following, following & added_me, before_id, limit)
        avatars = await self.feed.avatar_keys({post.owner_id for post in posts})
        for post in posts:
            post.owner_avatar = avatars.get(post.owner_id)
        return posts
