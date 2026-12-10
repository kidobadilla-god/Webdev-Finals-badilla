"""Request and response shapes (these also build the /docs page)."""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


def _clean(v):
    return v.strip() if isinstance(v, str) else v


class SignupIn(BaseModel):
    username: str = Field(min_length=3, max_length=30, examples=["maria"])
    display_name: str = Field(default="", max_length=50, examples=["Maria Santos"])
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username", mode="before")
    @classmethod
    def lower_username(cls, v):
        return _clean(v).lower() if isinstance(v, str) else v

    @field_validator("display_name", mode="before")
    @classmethod
    def clean_name(cls, v):
        return _clean(v)


class UserOut(BaseModel):
    id: int
    username: str
    name: str
    bio: str
    role: str
    post_count: int = 0


class ProfileUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    bio: str = Field(default="", max_length=160)

    @field_validator("name", "bio", mode="before")
    @classmethod
    def strip(cls, v):
        return _clean(v)


class PostIn(BaseModel):
    text: str = Field(min_length=1, max_length=280)

    @field_validator("text", mode="before")
    @classmethod
    def strip(cls, v):
        return _clean(v)


class PostOut(BaseModel):
    id: int
    text: str
    created_at: datetime
    by: str            # author username
    name: str          # author display name
    likes: int
    liked_by_me: bool
    can_delete: bool   # true for the owner and for admins


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
