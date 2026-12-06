from app.core.exceptions import CommentNotFound, MediaNotFound, PermissionDenied
from app.models.interactions import Comment
from app.models.media import Media
from app.models.user import User
from app.repositories.comment_repository import CommentRepository
from app.repositories.media_repository import MediaRepository
from app.schemas.comment import CommentResponse


class CommentService:
    def __init__(self, comments: CommentRepository, media: MediaRepository):
        self.comments = comments
        self.media = media

    async def list_for_media(self, media_id: int, viewer_id: int) -> list[CommentResponse]:
        media = await self._require_media(media_id)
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
        await self._require_media(media_id)
        comment = await self.comments.add(author.id, media_id, text)
        return CommentResponse(
            id=comment.id,
            text=comment.text,
            username=author.username,
            created_at=comment.created_at,
            can_delete=True,
        )

    async def delete(self, media_id: int, comment_id: int, viewer_id: int) -> None:
        media = await self._require_media(media_id)
        comment = await self.comments.get(comment_id, media_id)
        if comment is None:
            raise CommentNotFound()
        if not self._can_delete(comment, media, viewer_id):
            raise PermissionDenied()
        await self.comments.remove(comment)

    @staticmethod
    def _can_delete(comment: Comment, media: Media, viewer_id: int) -> bool:
        return viewer_id in (comment.user_id, media.owner_id)

    async def _require_media(self, media_id: int) -> Media:
        media = await self.media.get(media_id)
        if media is None:
            raise MediaNotFound()
        return media