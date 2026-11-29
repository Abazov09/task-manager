import logging
from fastapi import Request
from pydantic import BaseModel
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

logger = logging.getLogger('uvicorn.error')
CODES = {400: 'bad_request', 401: 'unauthorized', 403: 'forbidden',
         404: 'not_found', 409: 'conflict', 413: 'file_too_large',
         415: 'unsupported_media_type', 422: 'validation_error'}


class ErrorBody(BaseModel):
    code: str
    message: str
    details: dict | list[dict]


class ErrorResponse(BaseModel):
    error: ErrorBody


ERROR_RESPONSES = {status: {'model': ErrorResponse, 'description': code}
                   for status, code in CODES.items()}
ERROR_RESPONSES[500] = {'model': ErrorResponse, 'description': 'internal_error'}


def error_response(status, code, message, details=None, headers=None):
    return JSONResponse(status_code=status, headers=headers, content={'error': {
        'code': code, 'message': message, 'details': details if details is not None else {}}})


async def http_error(request: Request, exc: HTTPException):
    logger.info('HTTP %s %s %s', exc.status_code, request.method, request.url.path)
    message = exc.detail if isinstance(exc.detail, str) else 'Request failed'
    return error_response(exc.status_code, CODES.get(exc.status_code, 'http_error'),
                          message, headers=exc.headers)


async def validation_error(request: Request, exc: RequestValidationError):
    # Never echo input values (which may contain passwords or tokens).
    details = [{'field': '.'.join(map(str, item['loc'])), 'message': item['msg']}
               for item in exc.errors()]
    return error_response(422, 'validation_error', 'Invalid input data', details)


async def unexpected_error(request: Request, exc: Exception):
    logger.error('Unhandled error: %s %s (%s)', request.method, request.url.path,
                 type(exc).__name__)
    return error_response(500, 'internal_error', 'Internal server error')


def install_error_handlers(app):
    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_exception_handler(Exception, unexpected_error)
