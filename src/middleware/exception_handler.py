import structlog
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = structlog.get_logger("middleware.exception_handler")


class ExceptionHandlerMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):
        try:
            response = await call_next(request)
        except Exception as e:
            logger.exception(
                "Unhandled exception occurred",
                method=request.method,
                url=request.url.path,
                error=str(e),
            )

            return JSONResponse(
                status_code=500,
                content={"detail": "Internal Server Error"},
            )

        return response
