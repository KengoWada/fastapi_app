from typing import TYPE_CHECKING

from fastapi import Request
from redis.asyncio import Redis

if TYPE_CHECKING:

    from settings import RedisSettings


def create_redis_client(settings: "RedisSettings") -> Redis:
    """
    Create a Redis client instance.

    Args:
        settings (RedisSettings): The Redis settings.

    Returns:
        Redis: A Redis client instance.
    """
    return Redis(
        host=settings.host,
        port=settings.port,
        db=settings.db,
        password=settings.password,
    )


def get_redis_client(request: Request) -> Redis:
    return request.app.state.redis
