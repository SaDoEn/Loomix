from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.media import Media
from app.models.subscriptions import Subscription
from app.models.visibility import Visibility


class FeedRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def following_ids(self, user_id: int) -> set[int]:
        result = await self.db.execute(
            select(Subscription.target_user_id).where(Subscription.user_id == user_id)
        )
        return set(result.scalars())

    async def list_posts(
            self, owner_ids: set[int], circle_owner_ids: set[int], before_id: int | None, limit: int
    ) -> list[Media]:
        query = select(Media).options(selectinload(Media.owner)).where(
            Media.owner_id.in_(owner_ids),
            Media.is_avatar.is_not(True),
            or_(
                Media.visibility == Visibility.PUBLIC,
                and_(Media.visibility == Visibility.CIRCLE, Media.owner_id.in_(circle_owner_ids)),
            ),
        )
        if before_id is not None:
            query = query.where(Media.id < before_id)
        result = await self.db.execute(query.order_by(Media.id.desc()).limit(limit))
        return list(result.scalars())

    async def avatar_keys(self, owner_ids: set[int]) -> dict[int, str]:
        result = await self.db.execute(
            select(Media.owner_id, Media.file_url).where(
                Media.owner_id.in_(owner_ids), Media.is_avatar.is_(True)
            )
        )
        return dict(result.all())
