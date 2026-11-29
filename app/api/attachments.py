from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile, File, Response
from fastapi.responses import FileResponse
from sqlalchemy import select
from starlette.concurrency import run_in_threadpool
from app.api.deps import Session, CurrentUser, require_project
from app.api.tasks import check_task
from app.models import Attachment
from app.schemas.attachment import AttachmentRead
from app.services.attachments import save_file, stored_path, remove_file, log_upload

router = APIRouter(prefix='/api/v1', tags=['Attachments'])


@router.post('/tasks/{task_id}/attachments', response_model=AttachmentRead, status_code=201)
async def upload_attachment(task_id: int, session: Session, user: CurrentUser,
                            background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    await check_task(task_id, session, user)
    data = await save_file(file)
    attachment = Attachment(task_id=task_id, user_id=user.id, **data)
    session.add(attachment)
    try:
        await session.commit()
    except Exception:
        await session.rollback()
        await run_in_threadpool(remove_file, data['file_path'])
        raise
    await session.refresh(attachment)
    background_tasks.add_task(log_upload, attachment.id, task_id)
    return attachment


@router.get('/tasks/{task_id}/attachments', response_model=list[AttachmentRead])
async def list_attachments(task_id: int, session: Session, user: CurrentUser):
    await check_task(task_id, session, user)
    return (await session.scalars(select(Attachment).where(
        Attachment.task_id == task_id).order_by(Attachment.id))).all()


async def get_attachment(attachment_id, session, user):
    attachment = await session.get(Attachment, attachment_id)
    if attachment is None:
        raise HTTPException(404, 'Attachment not found')
    task = await check_task(attachment.task_id, session, user)
    return attachment, task


@router.get('/attachments/{attachment_id}', response_class=FileResponse)
async def download_attachment(attachment_id: int, session: Session, user: CurrentUser):
    attachment, _ = await get_attachment(attachment_id, session, user)
    path = stored_path(attachment.file_path)
    if not path.is_file():
        raise HTTPException(404, 'File not found')
    return FileResponse(path, media_type=attachment.content_type, filename=attachment.filename,
                        headers={'X-Content-Type-Options': 'nosniff'})


@router.delete('/attachments/{attachment_id}', status_code=204)
async def delete_attachment(attachment_id: int, session: Session, user: CurrentUser):
    attachment, task = await get_attachment(attachment_id, session, user)
    project = await require_project(task.project_id, session, user)
    if user.role != 'admin' and user.id not in (attachment.user_id, project.owner_id):
        raise HTTPException(403, 'Forbidden')
    key = attachment.file_path
    await session.delete(attachment)
    await session.commit()
    await run_in_threadpool(remove_file, key)
    return Response(status_code=204)
