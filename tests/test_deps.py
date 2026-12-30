from app.api.deps import get_comment_service, get_like_service, get_media_access


def test_like_and_comment_services_use_media_access():
    access = get_media_access(db=None)

    assert get_like_service(db=None, access=access).access is access
    assert get_comment_service(db=None, access=access).access is access
