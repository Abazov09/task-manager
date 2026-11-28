from typing import Generic, TypeVar
from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class UserRead(UserCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str | None = None
    owner_id: int = Field(gt=0)


class ProjectRead(ProjectCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TagRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    user_id: int = Field(gt=0)


class CommentRead(CommentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    task_id: int


T = TypeVar('T')


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int
