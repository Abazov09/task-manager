import logging
from app.core.config import get_settings
from pathlib import Path
from uuid import uuid4
from fastapi import HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

logger = logging.getLogger('uvicorn.error')
MAX_SIZE = 5 * 1024 * 1024
TYPES = {'.txt': 'text/plain', '.pdf': 'application/pdf',
         '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg'}


def upload_dir():
    return Path(get_settings().upload_dir).resolve()


def stored_path(name):
    return upload_dir() / Path(name).name


def valid_content(data, suffix):
    if suffix == '.pdf':
        return data.startswith(b'%PDF-')
    if suffix == '.png':
        return data.startswith(b'\x89PNG\r\n\x1a\n')
    if suffix in ('.jpg', '.jpeg'):
        return data.startswith(b'\xff\xd8\xff')
    try:
        data.decode('utf-8')
        return b'\x00' not in data
    except UnicodeDecodeError:
        return False


async def save_file(file: UploadFile):
    name = (file.filename or '').replace('\\', '/').split('/')[-1]
    suffix = Path(name).suffix.lower()
    try:
        if not name or len(name) > 255 or any(ord(c) < 32 for c in name):
            raise HTTPException(400, 'Invalid filename')
        if suffix not in TYPES or file.content_type != TYPES[suffix]:
            raise HTTPException(415, 'Unsupported file type')
        data = await file.read(MAX_SIZE + 1)
        if len(data) > MAX_SIZE:
            raise HTTPException(413, 'File too large')
        if not data or not valid_content(data, suffix):
            raise HTTPException(415, 'Invalid file content')
        key = uuid4().hex + suffix
        path = stored_path(key)
        await run_in_threadpool(path.parent.mkdir, parents=True, exist_ok=True)
        await run_in_threadpool(path.write_bytes, data)
        return dict(filename=name, file_path=key, content_type=TYPES[suffix], size=len(data))
    finally:
        await file.close()


def log_upload(attachment_id, task_id):
    logger.info('Attachment %s uploaded to task %s', attachment_id, task_id)


def remove_file(key):
    stored_path(key).unlink(missing_ok=True)
