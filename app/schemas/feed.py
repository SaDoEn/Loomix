from typing import Optional

from app.schemas.media import MediaResponse
from app.schemas.user import UserBrief


class FeedPostResponse(MediaResponse):
    owner: UserBrief
    owner_avatar: Optional[str] = None
