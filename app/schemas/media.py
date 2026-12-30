from datetime import datetime
from typing import Optional

from pydantic import BaseModel
from app.models.visibility import Visibility


class MediaResponse(BaseModel):
    id: int
    title: Optional[str] = None
    description: Optional[str] = None
    file_url: str
    file_type: str
    is_avatar: bool
    visibility: Visibility
    created_at: datetime
    likes_count: int = 0
    is_liked: bool = False
    url: str = ""

    class Config:
        from_attributes = True
