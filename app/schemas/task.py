from datetime import datetime
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.relations import Page, TagRead

TaskStatus = Literal['todo', 'in_progress', 'done', 'archived']
TagName = Annotated[str, Field(min_length=1, max_length=50)]


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str | None = None
    status: TaskStatus = 'todo'
    tags: list[TagName] = Field(default_factory=list, max_length=20)


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str | None
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
    project_id: int
    creator_id: int | None
    tags: list[TagRead]


TaskPage = Page[TaskRead]
