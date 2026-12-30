from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.repositories.media_repository import MediaRepository
from app.repositories.comment_repository import CommentRepository
from app.repositories.like_repository import LikeRepository
from app.repositories.circle_repository import CircleRepository
from app.repositories.user_repository import UserRepository
from app.repositories.feed_repository import FeedRepository
from app.services.feed_service import FeedService
from app.services.comment_service import CommentService
from app.services.like_service import LikeService
from app.services.circle_service import CircleService
from app.services.media_access import MediaAccess
from app.core.security import SECRET_KEY, ALGORITHM
from app.db.session import SessionLocal
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/users/login")


async def get_db():
    async with SessionLocal() as session:
        yield session


async def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: AsyncSession = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: Optional[str] = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    db_result = await db.execute(select(User).where(User.email == email))
    user = db_result.scalars().first()

    if user is None:
        raise credentials_exception

    return user

def get_media_access(db: AsyncSession = Depends(get_db)) -> MediaAccess:
    return MediaAccess(MediaRepository(db), CircleRepository(db))


def get_like_service(
        db: AsyncSession = Depends(get_db),
        access: MediaAccess = Depends(get_media_access),
) -> LikeService:
    return LikeService(LikeRepository(db), access)


def get_comment_service(
        db: AsyncSession = Depends(get_db),
        access: MediaAccess = Depends(get_media_access),
) -> CommentService:
    return CommentService(CommentRepository(db), access)

def get_circle_service(db: AsyncSession = Depends(get_db)) -> CircleService:
    return CircleService(CircleRepository(db), UserRepository(db), MediaRepository(db))

def get_feed_service(db: AsyncSession = Depends(get_db)) -> FeedService:
    return FeedService(FeedRepository(db), CircleRepository(db))
