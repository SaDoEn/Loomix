from fastapi import APIRouter, Depends

from app.api.deps import get_circle_service, get_comment_service, get_current_user, get_like_service
from app.models.user import User
from app.schemas.circle import VisibilityState, VisibilityUpdate
from app.schemas.comment import CommentCreate
from app.schemas.like import LikeState
from app.services.circle_service import CircleService
from app.services.comment_service import CommentService, CommentResponse
from app.services.like_service import LikeService

router = APIRouter()

@router.patch("/media/{media_id}/visibility", response_model=VisibilityState)
async def update_media_visibility(
        media_id: int,
        payload: VisibilityUpdate,
        service: CircleService = Depends(get_circle_service),
        current_user: User = Depends(get_current_user),
) -> VisibilityState:
    return await service.set_visibility(current_user.id, media_id, payload.visibility)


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