import pytest

from app.core.exceptions import MediaNotFound
from app.models.visibility import Visibility
from app.services.comment_service import CommentService
from app.services.like_service import LikeService
from app.services.media_access import MediaAccess
from tests.fakes import FakeCircleRepository, FakeCommentRepository, FakeLikeRepository, FakeMediaRepository, make_media

OWNER, FRIEND, STRANGER = 1, 2, 3
PUBLIC_ID, CIRCLE_ID, PRIVATE_ID = 10, 11, 12


def build_access():
    media = FakeMediaRepository([
        make_media(PUBLIC_ID, OWNER, Visibility.PUBLIC),
        make_media(CIRCLE_ID, OWNER, Visibility.CIRCLE),
        make_media(PRIVATE_ID, OWNER, Visibility.PRIVATE),
    ])
    return MediaAccess(media, FakeCircleRepository({(OWNER, FRIEND)}))


@pytest.mark.parametrize(
    "viewer, expected",
    [
        (OWNER, [PUBLIC_ID, CIRCLE_ID, PRIVATE_ID]),
        (FRIEND, [PUBLIC_ID, CIRCLE_ID]),
        (STRANGER, [PUBLIC_ID]),
    ],
)
async def test_visible_posts_depend_on_viewer(viewer, expected):
    posts = await build_access().visible_posts(OWNER, viewer)
    assert [post.id for post in posts] == expected


async def test_hidden_post_looks_missing():
    with pytest.raises(MediaNotFound):
        await build_access().get_viewable(PRIVATE_ID, FRIEND)


async def test_stranger_cannot_like_circle_post():
    service = LikeService(FakeLikeRepository(), build_access())
    with pytest.raises(MediaNotFound):
        await service.toggle(STRANGER, CIRCLE_ID)


async def test_stranger_cannot_read_comments_of_private_post():
    service = CommentService(FakeCommentRepository(), build_access())
    with pytest.raises(MediaNotFound):
        await service.list_for_media(PRIVATE_ID, STRANGER)
