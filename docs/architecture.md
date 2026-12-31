# Architecture

## Module responsibilities

| Module | Responsibility |
| --- | --- |
| `media_review.py` | CLI parsing, command dispatch, user-facing output |
| `media.py` | Media factory and concrete media classes |
| `db.py` | Environment loading and PostgreSQL connection creation |
| `repository.py` | Database operations for users, media, favorites, rankings, and reviews |
| `review_service.py` | Review validation, submission, CSV parsing, and bulk execution |
| `redis_cache.py` | Redis review cache and outage fallback |
| `notifications.py` | Review events, observer coordination, and notification persistence |
| `logging_config.py` | Console and rotating-file logging configuration |

## Review submission flow

1. `media_review.py` converts CLI values into a `ReviewInput`.
2. `review_service.add_review()` validates the rating.
3. PostgreSQL stores the review.
4. `ReviewSubject` publishes a `ReviewEvent`.
5. `FavoriteNotificationObserver` creates notifications for users who favorited
   the media.
6. `ConsoleReviewObserver` prints a live review alert.
7. The Redis cache entry for the media is invalidated.

An observer failure is isolated so it cannot prevent the remaining observers or
the review submission from continuing.

## Media factory

`MediaFactory.create()` maps the media type to a concrete dataclass:

- `movie`
- `web_show`
- `song`

The factory trims the title and rejects empty or unsupported values.

## Redis cache flow

When reviews are requested:

1. Look for `reviews:media:<media_id>` in Redis.
2. Deserialize cached JSON if found.
3. Otherwise query PostgreSQL.
4. Store the database result in Redis for 300 seconds.

Redis errors disable cache operations for 30 seconds. This circuit-breaker behavior
reduces repeated connection attempts during an outage.

## Bulk review concurrency

CSV reviews are converted to `ReviewInput` objects and submitted through a fixed
pool of five workers. The returned future list is in input order even though
database operations run concurrently.
