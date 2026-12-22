from unittest.mock import patch

from review_service import get_cached_media_reviews


def test_cached_reviews_skip_database_lookup():
    cached = [{"id": 1, "rating": 5}]

    with (
        patch("review_service.get_cached_reviews", return_value=cached),
        patch("review_service.get_reviews") as database_lookup,
        patch("review_service.cache_reviews") as cache_write,
    ):
        result = get_cached_media_reviews(4)

    assert result == cached
    database_lookup.assert_not_called()
    cache_write.assert_not_called()


def test_cache_miss_loads_and_caches_reviews():
    reviews = [{"id": 2, "rating": 4}]

    with (
        patch("review_service.get_cached_reviews", return_value=None),
        patch("review_service.get_reviews", return_value=reviews) as database_lookup,
        patch("review_service.cache_reviews") as cache_write,
    ):
        result = get_cached_media_reviews(7)

    assert result == reviews
    database_lookup.assert_called_once_with(7)
    cache_write.assert_called_once_with(7, reviews)