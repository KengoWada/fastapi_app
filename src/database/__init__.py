from typing import Annotated

from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .session import create_engine_and_sessionmaker, get_session_from_request

DBSession = Annotated[AsyncSession, Depends(get_session_from_request)]


__all__ = [
    "DBSession",
    "create_engine_and_sessionmaker",
    "get_session_from_request",
]
