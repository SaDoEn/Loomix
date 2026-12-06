from datetime import datetime

from pydantic import BaseModel, field_validator


class CommentCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def check_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Коментар не може бути порожнім")
        if len(value) > 1000:
            raise ValueError("Коментар занадто довгий (максимум 1000 символів)")
        return value


class CommentResponse(BaseModel):
    id: int
    text: str
    username: str
    created_at: datetime
    can_delete: bool