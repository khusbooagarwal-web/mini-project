import json
import os

import redis


def get_redis_client() -> redis.Redis:
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        db=int(os.getenv("REDIS_DB", "0")),
        decode_responses=True,
    )


def get_cached_reviews(media_id: int) -> list[dict] | None:
    value = get_redis_client().get(f"reviews:media:{media_id}")
    return json.loads(value) if value else None


def cache_reviews(media_id: int, reviews: list[dict]) -> None:
    get_redis_client().set(
        f"reviews:media:{media_id}",
        json.dumps(reviews),
        ex=300,
    )


def invalidate_reviews(media_id: int) -> None:
    get_redis_client().delete(f"reviews:media:{media_id}")