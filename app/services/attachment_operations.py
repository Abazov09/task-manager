from fastapi import HTTPException
from starlette.concurrency import run_in_threadpool
from app.services.access import require_project
from app.services.task_operations import check_task
from app.models import Attachment
from app.services.attachments import save_file, stored_path, remove_file

from app.repositories.entities import AttachmentRepository


async def upload_attachment(task_id, session, user, file):
    repository = AttachmentRepository(session)
    await check_task(task_id, session, user)
    data = await save_file(file)
    attachment = Attachment(task_id=task_id, user_id=user.id, **data)
    repository.add(attachment)
    try:
        await repository.commit()
    except Exception:
        await repository.rollback()
        await run_in_threadpool(remove_file, data['file_path'])
        raise
    await repository.refresh(attachment)
    return attachment


async def list_attachments(task_id, session, user):
    repository = AttachmentRepository(session)
    await check_task(task_id, session, user)
    return await repository.for_task(task_id)


async def get_attachment(attachment_id, session, user):
    repository = AttachmentRepository(session)
    attachment = await repository.get(Attachment, attachment_id)
    if attachment is None:
        raise HTTPException(404, 'Attachment not found')
    task = await check_task(attachment.task_id, session, user)
    return attachment, task


async def download_attachment(attachment_id, session, user):
    attachment, _ = await get_attachment(attachment_id, session, user)
    path = stored_path(attachment.file_path)
    if not path.is_file():
        raise HTTPException(404, 'File not found')
    return path, attachment


async def delete_attachment(attachment_id, session, user):
    repository = AttachmentRepository(session)
    attachment, task = await get_attachment(attachment_id, session, user)
    project = await require_project(task.project_id, session, user)
    if user.role != 'admin' and user.id not in (attachment.user_id, project.owner_id):
        raise HTTPException(403, 'Forbidden')
    key = attachment.file_path
    await repository.delete(attachment)
    await repository.commit()
    await run_in_threadpool(remove_file, key)
    return None
