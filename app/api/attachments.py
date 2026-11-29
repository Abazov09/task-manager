from fastapi import APIRouter, BackgroundTasks, UploadFile, File, Response
from fastapi.responses import FileResponse
from app.api.deps import Session, CurrentUser
from app.schemas.attachment import AttachmentRead

from app.services.attachments import log_upload
from app.services import attachment_operations as service

router = APIRouter(prefix='/api/v1', tags=['Attachments'])


@router.post('/tasks/{task_id}/attachments', response_model=AttachmentRead, status_code=201)
async def upload_attachment(task_id: int, session: Session, user: CurrentUser,
                            background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    attachment = await service.upload_attachment(task_id, session, user, file)
    background_tasks.add_task(log_upload, attachment.id, task_id)
    return attachment


@router.get('/tasks/{task_id}/attachments', response_model=list[AttachmentRead])
async def list_attachments(task_id: int, session: Session, user: CurrentUser):
    return await service.list_attachments(task_id, session, user)


@router.get('/attachments/{attachment_id}', response_class=FileResponse)
async def download_attachment(attachment_id: int, session: Session, user: CurrentUser):
    path, attachment = await service.download_attachment(attachment_id, session, user)
    return FileResponse(path, media_type=attachment.content_type, filename=attachment.filename,
                        headers={"X-Content-Type-Options": "nosniff"})


@router.delete('/attachments/{attachment_id}', status_code=204)
async def delete_attachment(attachment_id: int, session: Session, user: CurrentUser):
    await service.delete_attachment(attachment_id, session, user)
    return Response(status_code=204)
