import pytest

from app.models.visibility import Visibility
from app.services.visibility import can_view

OWNER, FRIEND, STRANGER = 1, 2, 3
OWNER_CIRCLE = {FRIEND}


@pytest.mark.parametrize(
    "visibility, viewer, expected",
    [
        (Visibility.PUBLIC, OWNER, True),
        (Visibility.PUBLIC, FRIEND, True),
        (Visibility.PUBLIC, STRANGER, True),
        (Visibility.CIRCLE, OWNER, True),
        (Visibility.CIRCLE, FRIEND, True),
        (Visibility.CIRCLE, STRANGER, False),
        (Visibility.PRIVATE, OWNER, True),
        (Visibility.PRIVATE, FRIEND, False),
        (Visibility.PRIVATE, STRANGER, False),
    ],
)
def test_visibility_rules(visibility, viewer, expected):
    assert can_view(OWNER, visibility, viewer, OWNER_CIRCLE) is expected