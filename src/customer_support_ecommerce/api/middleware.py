"""Request middleware: ids, access logs and safe handling of unexpected errors."""

import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from customer_support_ecommerce.core.errors import error_body
from customer_support_ecommerce.core.logging import request_id_ctx

logger = logging.getLogger("customer_support_ecommerce.access")

REQUEST_ID_HEADER = "X-Request-ID"
MAX_REQUEST_ID_LENGTH = 64


def _clean_request_id(value: str | None) -> str:
    """Reuse a caller's id if it is safe; otherwise create a new one."""
    if (
        value
        and len(value) <= MAX_REQUEST_ID_LENGTH
        and value.replace("-", "").isalnum()
    ):
        return value
    return uuid.uuid4().hex


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assign a request id, log the request and turn bugs into safe 500s."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = _clean_request_id(request.headers.get(REQUEST_ID_HEADER))
        token = request_id_ctx.set(request_id)
        start = time.perf_counter()
        try:
            try:
                response = await call_next(request)
            except Exception:
                # A bug escaped our code. Log the full stack trace (with the
                # request id), but never send internal details to the client.
                logger.exception("unhandled_error")
                response = JSONResponse(
                    status_code=500,
                    content=error_body(
                        "internal_error", "Something went wrong. Please try again."
                    ),
                )
            latency_ms = round((time.perf_counter() - start) * 1000, 1)
            response.headers[REQUEST_ID_HEADER] = request_id
            logger.info(
                "request",
                extra={
                    "fields": {
                        "method": request.method,
                        "path": request.url.path,
                        "status": response.status_code,
                        "latency_ms": latency_ms,
                    }
                },
            )
            return response
        finally:
            request_id_ctx.reset(token)
