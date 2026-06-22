import logging
from time import perf_counter
from uuid import uuid4

import structlog
from starlette.middleware.base import BaseHTTPMiddleware

logger = structlog.get_logger("middleware.logger")


def _response_status_level(status_code: int) -> int:
    """Determine the log level based on the HTTP response status code."""

    if status_code >= 500:
        return logging.ERROR
    elif status_code >= 400:
        return logging.WARNING
    else:
        return logging.INFO


class LoggerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):

        request_id = str(uuid4())

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)

        start = perf_counter()
        response = await call_next(request)
        duration = round(
            (perf_counter() - start) * 1000, 2
        )  # Duration in milliseconds to 2 decimal places

        level = _response_status_level(response.status_code)
        logger.log(
            level=level,
            event="Request completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            request_id=request_id,
            duration=duration,
        )

        return response
