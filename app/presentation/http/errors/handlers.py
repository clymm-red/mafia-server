from typing import cast

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from domain.errors import BUSINESS_ERRORS, DomainError
from domain.exceptions import DomainException
from infrastructure.logger import get_logger
from infrastructure.exceptions import INFRASTRUCTURE_EXCEPTIONS
from presentation.http.errors.payload import ErrorPayload


logger = get_logger(f"{__name__}.ErrorHandlers")

GENERIC_ERROR_MESSAGE = "Внутренняя ошибка сервера"


def _response(status_code: int, error_type: str, message: str) -> JSONResponse:
    payload: ErrorPayload = {"type": error_type, "message": message}
    return JSONResponse(status_code=status_code, content=payload)


def business_error_handler(_: Request, exc: Exception) -> JSONResponse:
    """Превращает ожидаемую бизнес-ошибку в HTTP-ответ."""
    error = cast(DomainError, exc)
    return _response(error.status_code, error.type, error.message)


def unexpected_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    """Скрывает детали непредвиденной ошибки от клиента."""
    error = cast(DomainException, exc)
    logger.error(str(error))
    logger.exception(error)
    return _response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        error.type,
        GENERIC_ERROR_MESSAGE,
    )


def request_validation_handler(_: Request, exc: Exception) -> JSONResponse:
    error = cast(RequestValidationError, exc)
    details = error.errors()
    message = "; ".join(
        f"{'.'.join(str(part) for part in item['loc'])}: {item['msg']}"
        for item in details
    )
    return _response(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "RequestValidation",
        message or "Некорректный запрос",
    )


def http_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    error = cast(StarletteHTTPException, exc)
    return _response(
        error.status_code,
        "HTTPException",
        str(error.detail),
    )


def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.error(str(exc))
    logger.exception(exc)
    return _response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "InternalServerError",
        GENERIC_ERROR_MESSAGE,
    )


def register_error_handlers(app: FastAPI) -> None:
    for error_type in BUSINESS_ERRORS:
        app.add_exception_handler(error_type, business_error_handler)

    app.add_exception_handler(DomainError, business_error_handler)

    for exception_type in INFRASTRUCTURE_EXCEPTIONS:
        app.add_exception_handler(exception_type, unexpected_exception_handler)

    app.add_exception_handler(DomainException, unexpected_exception_handler)
    app.add_exception_handler(
        RequestValidationError, request_validation_handler
    )
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
