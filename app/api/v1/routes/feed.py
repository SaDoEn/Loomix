from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_feed_service
from app.api.v1.routes.media import attach_likes
from app.models.user import User
from app.schemas.feed import FeedPostResponse
from app.services.feed_service import FeedService

router = APIRouter(prefix="/feed", tags=["feed"])


@router.get("", response_model=list[FeedPostResponse])
async def get_feed(
        before_id: int | None = None,
        limit: int = Query(12, ge=1, le=50),
        service: FeedService = Depends(get_feed_service),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user),
):
    posts = await service.page(current_user.id, before_id, limit)
    return await attach_likes(db, posts, current_user)
