from sqlalchemy import select, func, insert, delete, or_
from app.models import User, Project, Comment, Attachment
from app.models.membership import project_members
from app.repositories.base import Repository


class UserRepository(Repository):
    async def by_email(self, email):
        return await self.scalar(select(User).where(User.email == email))


class ProjectRepository(Repository):
    @staticmethod
    def visible_ids(user_id, is_admin):
        if is_admin:
            return select(Project.id)
        return select(Project.id).where(or_(Project.owner_id == user_id,
            Project.id.in_(select(project_members.c.project_id).where(
                project_members.c.user_id == user_id))))

    async def page(self, visible, page, size):
        condition = Project.id.in_(visible)
        total = await self.scalar(select(func.count(Project.id)).where(condition))
        items = (await self.scalars(select(Project).where(condition).order_by(Project.id)
                                   .offset((page - 1) * size).limit(size))).all()
        return items, total

    async def member(self, project_id, user_id):
        return await self.scalar(select(project_members.c.user_id).where(
            project_members.c.project_id == project_id, project_members.c.user_id == user_id))

    async def add_member(self, project_id, user_id):
        await self.execute(insert(project_members).values(project_id=project_id, user_id=user_id))

    async def remove_member(self, project_id, user_id):
        await self.execute(delete(project_members).where(project_members.c.project_id == project_id,
                                                        project_members.c.user_id == user_id))


class CommentRepository(Repository):
    async def page(self, task_id, page, size):
        query = select(Comment).where(Comment.task_id == task_id).order_by(Comment.id)
        total = await self.scalar(select(func.count(Comment.id)).where(Comment.task_id == task_id))
        items = (await self.scalars(query.offset((page - 1) * size).limit(size))).all()
        return items, total


class AttachmentRepository(Repository):
    async def for_task(self, task_id):
        return (await self.scalars(select(Attachment).where(
            Attachment.task_id == task_id).order_by(Attachment.id))).all()
