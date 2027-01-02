"""One consistent error format for every failure the API returns.

Every error response looks like this, so clients handle errors in one place:

    {"error": {"code": "not_found", "message": "...", "request_id": "..."}}
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from customer_support_ecommerce.core.logging import request_id_ctx

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base class for errors we raise on purpose, with a stable code and status."""

    status_code: int = 500
    code: str = "internal_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    """A requested resource (order, customer, document) does not exist."""

    status_code = 404
    code = "not_found"


class LLMUnavailableError(AppError):
    """The language model provider failed, timed out or is not configured."""

    status_code = 503
    code = "llm_unavailable"


def error_body(code: str, message: str) -> dict[str, dict[str, str]]:
    """Build the standard error payload, including the current request id."""
    return {
        "error": {"code": code, "message": message, "request_id": request_id_ctx.get()}
    }


async def _handle_app_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, AppError):  # narrows the type for the type checker
        raise exc
    logger.warning(
        "app_error", extra={"fields": {"code": exc.code, "detail": exc.message}}
    )
    return JSONResponse(
        status_code=exc.status_code, content=error_body(exc.code, exc.message)
    )


async def _handle_validation_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, RequestValidationError):
        raise exc
    first = exc.errors()[0] if exc.errors() else {}
    location = ".".join(str(part) for part in first.get("loc", []))
    message = f"{location}: {first.get('msg', 'invalid request')}"
    return JSONResponse(
        status_code=422, content=error_body("validation_error", message)
    )


async def _handle_http_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, StarletteHTTPException):
        raise exc
    code = "not_found" if exc.status_code == 404 else "http_error"
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(code, str(exc.detail)),
        headers=exc.headers,
    )


def register_error_handlers(app: FastAPI) -> None:
    """Register handlers for expected errors.

    Unexpected errors (bugs) are caught in RequestContextMiddleware instead.
    """
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_error)
