from unittest.mock import MagicMock, patch

import redis

import redis_cache


def setup_function():
    redis_cache._unavailable_until = 0.0


def test_reviews_round_trip_through_cache():
    client = MagicMock()
    client.get.return_value = '[{"id": 1}]'

    with patch("redis_cache.get_redis_client", return_value=client):
        redis_cache.cache_reviews(4, [{"id": 1}])
        cached = redis_cache.get_cached_reviews(4)
        redis_cache.invalidate_reviews(4)

    client.set.assert_called_once_with("reviews:media:4", '[{"id": 1}]', ex=300)
    assert cached == [{"id": 1}]
    client.delete.assert_called_once_with("reviews:media:4")


def test_redis_outage_falls_back_without_raising_or_retrying():
    client = MagicMock()
    client.get.side_effect = redis.ConnectionError("down")

    with patch("redis_cache.get_redis_client", return_value=client) as factory:
        assert redis_cache.get_cached_reviews(4) is None
        redis_cache.cache_reviews(4, [])
        redis_cache.invalidate_reviews(4)

    assert factory.call_count == 1
