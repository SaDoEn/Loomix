from pydantic import BaseModel

from app.models.visibility import Visibility


class CircleState(BaseModel):
    in_circle: bool


class VisibilityUpdate(BaseModel):
    visibility: Visibility


class VisibilityState(BaseModel):
    media_id: int
    visibility: Visibility