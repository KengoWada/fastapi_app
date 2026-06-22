from typing import TYPE_CHECKING, AsyncGenerator

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

    from settings import DatabaseSettings


def create_engine_and_sessionmaker(
    database_settings: "DatabaseSettings",
) -> tuple["AsyncEngine", "async_sessionmaker[AsyncSession]"]:
    """
    Create a SQLAlchemy session for the given database settings.

    Args:
        database_settings (DatabaseSettings): The database settings.

    Returns:
        tuple["AsyncEngine", "async_sessionmaker[AsyncSession]"]: A tuple containing the SQLAlchemy async engine and async sessionmaker instance.
    """

    engine = create_async_engine(
        database_settings.url,
        echo=database_settings.echo,
        pool_size=database_settings.pool_size,
        max_overflow=database_settings.max_overflow,
        pool_recycle=database_settings.pool_recycle,
        pool_timeout=database_settings.pool_timeout,
        pool_pre_ping=database_settings.pool_pre_ping,
    )

    async_session_maker = async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False
    )
    return engine, async_session_maker


async def get_session_from_request(
    request: Request,
) -> AsyncGenerator["AsyncSession", None]:

    AsyncSession_: "async_sessionmaker[AsyncSession]" = request.app.state.sessionmaker

    async with AsyncSession_() as session:
        yield session
