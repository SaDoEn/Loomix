from app.core.exceptions import MediaNotFound
from app.models.media import Media
from app.repositories.circle_repository import CircleRepository
from app.repositories.media_repository import MediaRepository
from app.services.visibility import can_view
from app.models.visibility import Visibility


class MediaAccess:
    def __init__(self, media: MediaRepository, circle: CircleRepository):
        self.media = media
        self.circle = circle

    async def get_viewable(self, media_id: int, viewer_id: int) -> Media:
        media = await self.media.get(media_id)
        if media is None:
            raise MediaNotFound()
        circle = set()
        if media.visibility == Visibility.CIRCLE:
            circle = await self.circle.member_ids(media.owner_id)
        if not can_view(media.owner_id, media.visibility, viewer_id, circle):
            raise MediaNotFound()
        return media

    async def visible_posts(self, owner_id: int, viewer_id: int) -> list[Media]:
        posts = await self.media.list_posts(owner_id)
        circle = await self.circle.member_ids(owner_id)
        return [post for post in posts if can_view(owner_id, post.visibility, viewer_id, circle)]
