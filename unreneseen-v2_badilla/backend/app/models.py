"""Database tables."""
from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel


def now():
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    name: str
    bio: str = ""
    password_hash: str
    role: str = "user"  # "user" or "admin"
    created_at: datetime = Field(default_factory=now)


class Post(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    text: str
    created_at: datetime = Field(default_factory=now)


class Like(SQLModel, table=True):
    # composite primary key = one like per user per post
    user_id: int = Field(foreign_key="user.id", primary_key=True)
    post_id: int = Field(foreign_key="post.id", primary_key=True)
