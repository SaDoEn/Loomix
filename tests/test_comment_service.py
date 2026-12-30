import pytest

from app.core.exceptions import MediaNotFound, PermissionDenied
from app.services.comment_service import CommentService
from app.services.media_access import MediaAccess
from tests.fakes import FakeCircleRepository, FakeCommentRepository, FakeMediaRepository, make_comment, make_media

OWNER, AUTHOR, STRANGER = 1, 2, 3
MEDIA_ID = 10


def build_service():
    media = FakeMediaRepository([make_media(MEDIA_ID, OWNER)])
    comments = FakeCommentRepository([make_comment(1, AUTHOR, MEDIA_ID)])
    return CommentService(comments, MediaAccess(media, FakeCircleRepository())), comments


async def test_stranger_cannot_delete_comment():
    service, _ = build_service()
    with pytest.raises(PermissionDenied):
        await service.delete(MEDIA_ID, 1, STRANGER)


async def test_author_can_delete_own_comment():
    service, comments = build_service()
    await service.delete(MEDIA_ID, 1, AUTHOR)
    assert comments.items == {}


async def test_post_owner_can_delete_any_comment():
    service, comments = build_service()
    await service.delete(MEDIA_ID, 1, OWNER)
    assert comments.items == {}


async def test_commenting_on_missing_media_raises_not_found():
    service, _ = build_service()
    with pytest.raises(MediaNotFound):
        await service.list_for_media(999, AUTHOR)


async def test_can_delete_flag_depends_on_viewer():
    service, _ = build_service()
    as_stranger = await service.list_for_media(MEDIA_ID, STRANGER)
    as_author = await service.list_for_media(MEDIA_ID, AUTHOR)
    assert as_stranger[0].can_delete is False
    assert as_author[0].can_delete is True
