import pytest

from app.core.exceptions import MediaNotFound
from app.services.like_service import LikeService
from app.services.media_access import MediaAccess
from tests.fakes import FakeCircleRepository, FakeLikeRepository, FakeMediaRepository, make_media


def build_service():
    media = FakeMediaRepository([make_media(10, owner_id=1)])
    return LikeService(FakeLikeRepository(), MediaAccess(media, FakeCircleRepository()))


async def test_first_toggle_sets_like():
    state = await build_service().toggle(user_id=2, media_id=10)
    assert state.is_liked is True
    assert state.likes_count == 1


async def test_second_toggle_removes_like():
    service = build_service()
    await service.toggle(user_id=2, media_id=10)
    state = await service.toggle(user_id=2, media_id=10)
    assert state.is_liked is False
    assert state.likes_count == 0


async def test_like_on_missing_media_raises_not_found():
    with pytest.raises(MediaNotFound):
        await build_service().toggle(user_id=2, media_id=999)
