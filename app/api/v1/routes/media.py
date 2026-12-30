from typing import Optional, List

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_media_access
from app.models.interactions import Like
from app.models.media import Media
from app.models.visibility import Visibility
from app.models.user import User
from app.schemas.media import MediaResponse
from app.services.media import MediaService
from app.services.media_access import MediaAccess
from app.services.upload_validation import read_validated_upload
from app.storage.s3 import storage

router = APIRouter(prefix="/media", tags=["media"])


@router.post("/upload-avatar", response_model=MediaResponse, status_code=status.HTTP_201_CREATED)
async def upload_avatar(
        file: UploadFile = File(...),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    upload = await read_validated_upload(file, {"image"})
    return await MediaService.create_user_media(
        db=db, upload=upload, user_id=current_user.id, is_avatar=True
    )


@router.post("/upload-post", response_model=MediaResponse, status_code=status.HTTP_201_CREATED)
async def upload_post(
        file: UploadFile = File(...),
        title: Optional[str] = Form(None),
        description: Optional[str] = Form(None),
        visibility: Visibility = Form(Visibility.PUBLIC),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    upload = await read_validated_upload(file, {"image", "video"})
    post = await MediaService.create_user_media(
        db=db, upload=upload, user_id=current_user.id,
        is_avatar=False, title=title, description=description, visibility=visibility,
    )
    return (await attach_urls([post]))[0]


@router.get("/my-posts", response_model=List[MediaResponse])
async def get_my_posts(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Media).where(Media.owner_id == current_user.id, Media.is_avatar == False).order_by(
            Media.created_at.desc())
    )
    posts = result.scalars().all()
    return await attach_likes(db, posts, current_user)


@router.delete("/delete-post/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
        post_id: int,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Media).where(Media.id == post_id))
    post = result.scalars().first()

    if not post:
        raise HTTPException(status_code=404, detail="Пост не знайдено")

    if post.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="У вас немає прав на видалення цього поста")

    await db.delete(post)
    await db.commit()
    await storage.delete_file(post.file_url)

    return None


@router.get("/get-avatar", response_model=Optional[MediaResponse])
async def get_my_avatar(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Media)
        .where(Media.owner_id == current_user.id, Media.is_avatar == True)
        .order_by(Media.created_at.desc())
    )
    return result.scalars().first()


async def attach_likes(db, posts, current_user):
    ids = [p.id for p in posts]
    counts = await db.execute(
        select(Like.media_id, func.count()).where(Like.media_id.in_(ids)).group_by(Like.media_id)
    )
    likes_count = dict(counts.all())
    mine = await db.execute(
        select(Like.media_id).where(Like.user_id == current_user.id, Like.media_id.in_(ids))
    )
    liked_ids = set(mine.scalars().all())
    for p in posts:
        p.likes_count = likes_count.get(p.id, 0)
        p.is_liked = p.id in liked_ids
    return await attach_urls(posts)


@router.get("/user-posts/{user_id}", response_model=List[MediaResponse])
async def get_user_posts(
        user_id: int,
        access: MediaAccess = Depends(get_media_access),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user),
):
    posts = await access.visible_posts(user_id, current_user.id)
    return await attach_likes(db, posts, current_user)

async def attach_urls(posts):
    urls = await storage.temporary_urls([post.file_url for post in posts])
    for post in posts:
        post.url = urls[post.file_url]
    return posts
