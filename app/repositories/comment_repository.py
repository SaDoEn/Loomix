from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interactions import Comment
from app.models.user import User


class CommentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_with_authors(self, media_id: int):
        result = await self.db.execute(
            select(Comment, User.username)
            .join(User, User.id == Comment.user_id)
            .where(Comment.media_id == media_id)
            .order_by(Comment.created_at.asc())
        )
        return result.all()

    async def get(self, comment_id: int, media_id: int) -> Comment | None:
        result = await self.db.execute(
            select(Comment).where(Comment.id == comment_id, Comment.media_id == media_id)
        )
        return result.scalar_one_or_none()

    async def add(self, user_id: int, media_id: int, text: str) -> Comment:
        comment = Comment(user_id=user_id, media_id=media_id, text=text)
        self.db.add(comment)
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def remove(self, comment: Comment) -> None:
        await self.db.delete(comment)
        await self.db.commit()