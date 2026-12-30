from app.core.exceptions import CommentNotFound, PermissionDenied
from app.models.interactions import Comment
from app.models.media import Media
from app.models.user import User
from app.repositories.comment_repository import CommentRepository
from app.services.media_access import MediaAccess
from app.schemas.comment import CommentResponse


class CommentService:
    def __init__(self, comments: CommentRepository, access: MediaAccess):
        self.comments = comments
        self.access = access

    async def list_for_media(self, media_id: int, viewer_id: int) -> list[CommentResponse]:
        media = await self.access.get_viewable(media_id, viewer_id)
        rows = await self.comments.list_with_authors(media_id)
        return [
            CommentResponse(
                id=comment.id,
                text=comment.text,
                username=username,
                created_at=comment.created_at,
                can_delete=self._can_delete(comment, media, viewer_id),
            )
            for comment, username in rows
        ]

    async def add(self, media_id: int, author: User, text: str) -> CommentResponse:
        await self.access.get_viewable(media_id, author.id)
        comment = await self.comments.add(author.id, media_id, text)
        return CommentResponse(
            id=comment.id,
            text=comment.text,
            username=author.username,
            created_at=comment.created_at,
            can_delete=True,
        )

    async def delete(self, media_id: int, comment_id: int, viewer_id: int) -> None:
        media = await self.access.get_viewable(media_id, viewer_id)
        comment = await self.comments.get(comment_id, media_id)
        if comment is None:
            raise CommentNotFound()
        if not self._can_delete(comment, media, viewer_id):
            raise PermissionDenied()
        await self.comments.remove(comment)

    @staticmethod
    def _can_delete(comment: Comment, media: Media, viewer_id: int) -> bool:
        return viewer_id in (comment.user_id, media.owner_id)
