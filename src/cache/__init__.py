from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis

from .redis_cache import create_redis_client, get_redis_client

RedisClient = Annotated[Redis, Depends(get_redis_client)]


__all__ = [
    "RedisClient",
    "create_redis_client",
    "get_redis_client",
]
