"""Redis cache helper functions."""

from typing import Callable, Optional

import redis

from core.config import settings


_redis_client: redis.Redis | None = None


def get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


def cache_result(key: str, ttl: int, fallback: Callable[[], str]) -> str:
    client = get_redis_client()
    cached = client.get(key)
    if cached:
        return cached
    value = fallback()
    client.setex(key, ttl, value)
    return value


