from typing import TYPE_CHECKING

from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.tag import task_tags

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.tag import Tag
    from app.models.comment import Comment

class Task(Base):
    __tablename__ = 'tasks'

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), server_default='todo')
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    project_id: Mapped[int] = mapped_column(ForeignKey('projects.id', name='fk_tasks_project', ondelete='CASCADE'))
    creator_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    project: Mapped['Project'] = relationship(back_populates='tasks')
    tags: Mapped[list['Tag']] = relationship(secondary=task_tags, back_populates='tasks', lazy='selectin')
    comments: Mapped[list['Comment']] = relationship(back_populates='task', passive_deletes=True)
