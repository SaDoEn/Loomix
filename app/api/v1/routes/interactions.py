from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_like_service
from app.models.interactions import Comment
from app.models.media import Media
from app.models.user import User
from app.schemas.like import LikeState
from app.services.like_service import LikeService
from app.services.comment_service import CommentService, CommentResponse
from app.schemas.comment import CommentCreate
from app.api.deps import get_comment_service


router = APIRouter()

@router.patch("/media/{media_id}/visibility")
async def update_media_visibility(
        media_id: int,
        payload: dict,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    stmt = select(Media).where(Media.id == media_id, Media.owner_id == current_user.id)
    res = await db.execute(stmt)
    media = res.scalar_one_or_none()

    if not media:
        raise HTTPException(status_code=404, detail="Медіа не знайдено або немає доступу")

    if "is_private" in payload:
        media.is_private = payload["is_private"]
    if "is_close_friends" in payload:
        media.is_close_friends = payload["is_close_friends"]

    await db.commit()
    return {"message": "Видимість оновлено", "is_private": media.is_private, "is_close_friends": media.is_close_friends}

@router.delete("/media/{media_id}/comments/{comment_id}")
async def delete_comment(
        media_id: int,
        comment_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    res = await db.execute(select(Comment).where(Comment.id == comment_id, Comment.media_id == media_id))
    comment = res.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=404, detail="Коментар не знайдено")

    media = (await db.execute(select(Media).where(Media.id == media_id))).scalar_one_or_none()
    if comment.user_id != current_user.id and (media is None or media.owner_id != current_user.id):
        raise HTTPException(status_code=403, detail="Немає права видалити цей коментар")

    await db.delete(comment)
    await db.commit()
    return {"deleted": True}

@router.post("/media/{media_id}/like", response_model=LikeState)
async def toggle_like(
    media_id: int,
    service: LikeService = Depends(get_like_service),
    current_user: User = Depends(get_current_user),
):
    return await service.toggle(current_user.id, media_id)


@router.get("/media/{media_id}/comments", response_model=list[CommentResponse])
async def get_comments(
    media_id: int,
    service: CommentService = Depends(get_comment_service),
    current_user: User = Depends(get_current_user),
):
    return await service.list_for_media(media_id, current_user.id)


@router.post("/media/{media_id}/comments", response_model=CommentResponse)
async def add_comment(
    media_id: int,
    payload: CommentCreate,
    service: CommentService = Depends(get_comment_service),
    current_user: User = Depends(get_current_user),
):
    return await service.add(media_id, current_user, payload.text)


@router.delete("/media/{media_id}/comments/{comment_id}", status_code=204)
async def delete_comment(
    media_id: int,
    comment_id: int,
    service: CommentService = Depends(get_comment_service),
    current_user: User = Depends(get_current_user),
):
    await service.delete(media_id, comment_id, current_user.id)