from pydantic import BaseModel

class LikeState(BaseModel):
    is_liked: bool
    likes_count: int
