from app.core.exceptions import CannotAddSelfToCircle, MediaNotFound, PermissionDenied, UserNotFound
from app.repositories.circle_repository import CircleRepository
from app.repositories.media_repository import MediaRepository
from app.repositories.user_repository import UserRepository
from app.schemas.circle import CircleState, VisibilityState
from app.models.visibility import Visibility


class CircleService:
    def __init__(self, circle: CircleRepository, users: UserRepository, media: MediaRepository):
        self.circle = circle
        self.users = users
        self.media = media

    async def toggle_member(self, owner_id: int, member_id: int) -> CircleState:
        if owner_id == member_id:
            raise CannotAddSelfToCircle()
        if await self.users.get(member_id) is None:
            raise UserNotFound()

        existing = await self.circle.find(owner_id, member_id)
        if existing:
            await self.circle.remove(existing)
            return CircleState(in_circle=False)
        await self.circle.add(owner_id, member_id)
        return CircleState(in_circle=True)

    async def set_visibility(self, owner_id: int, media_id: int, visibility: Visibility) -> VisibilityState:
        media = await self.media.get(media_id)
        if media is None:
            raise MediaNotFound()
        if media.owner_id != owner_id:
            raise PermissionDenied()

        media.visibility = visibility
        await self.media.save()
        return VisibilityState(media_id=media.id, visibility=visibility)

    async def is_member(self, owner_id: int, member_id: int) -> bool:
        return await self.circle.find(owner_id, member_id) is not None
