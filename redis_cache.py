import json
import logging
import os
import time

import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

logger = logging.getLogger(__name__)

# After a Redis failure, skip the cache for a short time instead of retrying
# (and waiting on timeouts) for every call.
_RETRY_AFTER_SECONDS = 30
_unavailable_until = 0.0

# redis.Redis() is provided by the Python Redis library (redis-py).
# It creates a client configured to communicate with a Redis server.
def get_redis_client() -> redis.Redis:
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        db=int(os.getenv("REDIS_DB", "0")),
        decode_responses=True,
        socket_connect_timeout=1,
        socket_timeout=1,
        retry=Retry(NoBackoff(), 0),
    )


# The cache is an optimisation: if Redis is down, fall back to the database.
def _call(operation, *args, **kwargs):
    global _unavailable_until
    if time.monotonic() < _unavailable_until:
        logger.debug("Redis call skipped while cache is unavailable: %s", operation)
        return None
    try:
        return getattr(get_redis_client(), operation)(*args, **kwargs)
    except redis.RedisError as error:
        _unavailable_until = time.monotonic() + _RETRY_AFTER_SECONDS
        logger.warning(
            "Redis %s failed; cache disabled for %s seconds: %s",
            operation,
            _RETRY_AFTER_SECONDS,
            error,
        )
        return None


def get_cached_reviews(media_id: int) -> list[dict] | None:
    value = _call("get", f"reviews:media:{media_id}")
    return json.loads(value) if value else None


def cache_reviews(media_id: int, reviews: list[dict]) -> None:
    _call("set", f"reviews:media:{media_id}", json.dumps(reviews), ex=300)


def invalidate_reviews(media_id: int) -> None:
    _call("delete", f"reviews:media:{media_id}")
