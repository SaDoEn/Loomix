import pytest

from app.core.exceptions import CannotAddSelfToCircle, MediaNotFound, PermissionDenied, UserNotFound
from app.models.visibility import Visibility
from app.services.circle_service import CircleService
from tests.fakes import FakeCircleRepository, FakeMediaRepository, FakeUserRepository, make_media, make_user

OWNER, FRIEND = 1, 2


def build_service(circle_pairs=()):
    return CircleService(
        FakeCircleRepository(circle_pairs),
        FakeUserRepository([make_user(OWNER), make_user(FRIEND)]),
        FakeMediaRepository([make_media(10, owner_id=OWNER)]),
    )


async def test_first_toggle_adds_member():
    service = build_service()
    state = await service.toggle_member(OWNER, FRIEND)
    assert state.in_circle is True
    assert await service.circle.member_ids(OWNER) == {FRIEND}


async def test_second_toggle_removes_member():
    service = build_service({(OWNER, FRIEND)})
    state = await service.toggle_member(OWNER, FRIEND)
    assert state.in_circle is False
    assert await service.circle.member_ids(OWNER) == set()


async def test_cannot_add_self_to_circle():
    with pytest.raises(CannotAddSelfToCircle):
        await build_service().toggle_member(OWNER, OWNER)


async def test_cannot_add_missing_user():
    with pytest.raises(UserNotFound):
        await build_service().toggle_member(OWNER, 999)


async def test_owner_changes_visibility():
    service = build_service()
    state = await service.set_visibility(OWNER, 10, Visibility.CIRCLE)
    assert state.visibility is Visibility.CIRCLE
    assert service.media.items[10].visibility is Visibility.CIRCLE

async def test_is_member_depends_on_direction():
    service = build_service({(OWNER, FRIEND)})
    assert await service.is_member(OWNER, FRIEND) is True
    assert await service.is_member(FRIEND, OWNER) is False

async def test_other_user_cannot_change_visibility():
    with pytest.raises(PermissionDenied):
        await build_service().set_visibility(FRIEND, 10, Visibility.PRIVATE)


async def test_visibility_of_missing_media_raises_not_found():
    with pytest.raises(MediaNotFound):
        await build_service().set_visibility(OWNER, 999, Visibility.PRIVATE)
