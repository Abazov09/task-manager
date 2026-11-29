from sqlalchemy import Column, ForeignKey, Integer, Table
from app.db.base import Base

project_members = Table(
    'project_members', Base.metadata,
    Column('project_id', Integer, ForeignKey('projects.id', ondelete='CASCADE'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
)
