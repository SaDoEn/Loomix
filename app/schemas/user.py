import re
from typing import Optional

from pydantic import BaseModel, EmailStr, ConfigDict, field_validator


class UserCreate(BaseModel):
    email: EmailStr
    username: str
    tag: str
    password: str

    @field_validator('tag')
    @classmethod
    def check_tag(cls, v):
        v = v.strip().lower()
        if (not re.fullmatch(r'[a-z0-9_.]{3,24}', v)
                or v.startswith('.') or v.endswith('.') or '..' in v):
            raise ValueError('Тег: 3–24 символів: a-z, 0-9, _ і . (крапка не на краях і не подвійна)')
        return v

    @field_validator('username')
    @classmethod
    def check_username(cls, v):
        v = v.strip()
        if not 1 <= len(v) <= 40:
            raise ValueError("Ім'я: від 1 до 40 символів")
        return v

    @field_validator('password')
    @classmethod
    def check_password(cls, v):
        if len(v) < 8:
            raise ValueError('Пароль: щонайменше 8 символів')
        if len(v.encode('utf-8')) > 72:
            raise ValueError("Пароль занадто довгий. Скоротіть його")
        return v


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    username: str
    tag: str
    is_active: bool
    followers_count: int = 0
    following_count: int = 0

    model_config = ConfigDict(from_attributes=True)


class UserPublicProfile(BaseModel):
    id: int
    username: str
    tag: str
    avatar_url: Optional[str] = None
    followers_count: int = 0
    following_count: int = 0
    is_following: bool = False
    in_circle: bool = False

    model_config = ConfigDict(from_attributes=True)


class UserBrief(BaseModel):
    id: int
    username: str
    tag: str

    model_config = ConfigDict(from_attributes=True)
