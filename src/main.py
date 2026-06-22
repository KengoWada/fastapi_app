from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

import structlog
import uvicorn
from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from cache import create_redis_client
from database import create_engine_and_sessionmaker
from logger import setup_logger
from middleware import ExceptionHandlerMiddleware, LoggerMiddleware
from routes import routers
from settings import (
    AppSettings,
    DatabaseSettings,
    LoggerSettings,
    RedisSettings,
    TelemetrySettings,
)
from telemetry import setup_telemetry, shutdown_telemetry

if TYPE_CHECKING:
    pass


API_VERSION = "/api/v1"


app_settings = AppSettings()  # pyright: ignore[reportCallIssue]
logger_settings = LoggerSettings()
telemetry_settings = TelemetrySettings()

# Set up telemetry first to ensure that any logs during startup include OpenTelemetry spans
setup_telemetry(app_settings=app_settings, telemetry_settings=telemetry_settings)

# Set up logger after telemetry to ensure that OpenTelemetry spans are included in the logs
setup_logger(logger_settings=logger_settings)

logger = structlog.get_logger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan function to perform startup and shutdown tasks.
    """

    app.state.startup_complete = False

    logger.info("Starting database engine and sessionmaker...")
    engine, sessionmaker = create_engine_and_sessionmaker(
        database_settings=DatabaseSettings()  # pyright: ignore[reportCallIssue]
    )
    app.state.engine = engine
    app.state.sessionmaker = sessionmaker

    logger.info("Starting Redis client...")
    redis_client = create_redis_client(
        RedisSettings()  # pyright: ignore[reportCallIssue]
    )
    app.state.redis = redis_client

    app.state.startup_complete = True

    yield

    # Perform shutdown tasks here (e.g., close database connections, cleanup resources, etc.)
    shutdown_telemetry()

    await engine.dispose()

    logger.info("Closing Redis client...")
    await redis_client.aclose()


def main():
    app = FastAPI(
        title=app_settings.name,
        lifespan=lifespan,
    )
    app.state.settings = app_settings

    FastAPIInstrumentor.instrument_app(app)

    app.add_middleware(ExceptionHandlerMiddleware)
    app.add_middleware(LoggerMiddleware)

    for router in routers:
        app.include_router(router, prefix=API_VERSION)

    uvicorn.run(
        app,
        host=app_settings.host,
        port=app_settings.port,
        access_log=False,
        log_config=None,
    )


if __name__ == "__main__":
    main()
