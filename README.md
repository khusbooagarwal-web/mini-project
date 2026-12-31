# Media Review CLI

A command-line application for reviewing movies, web shows, and songs.

## Stack

- Python (CLI, `ThreadPoolExecutor` for concurrent submissions)
- PostgreSQL (`schema.sql`, connection via `DATABASE_URL` in `.env`)
- Redis (caches reviews per media item for 5 minutes; if Redis is down the app falls back to the database)
- Factory pattern (`media.py`) for Movie / WebShow / Song
- Observer pattern (`notifications.py`) for new-review alerts
- pytest

## Setup

```
pip install -r requirements.txt
copy .env.example .env      # set DATABASE_URL (and optionally REDIS_HOST/PORT/DB)
psql -d media_review -f schema.sql
```

## Commands

| Operation | Command |
| --- | --- |
| Create user | `python media_review.py --add-user <username>` |
| Add media | `python media_review.py --add-media <movie\|web_show\|song> <title>` |
| View all media | `python media_review.py --list` |
| Add a review | `python media_review.py --user-id <id> --review <media_id> <rating 1-5> <comment>` |
| Add multiple reviews | `python media_review.py --bulk-review <file_name> <user_id>` (or `--user-id <id> --bulk-review <file_name>`) |
| Show reviews (cached) | `python media_review.py --reviews <media_id>` |
| Search by title | `python media_review.py --search <title>` |
| Top-rated | `python media_review.py --top-rated` |
| Recommendations | `python media_review.py --recommend <user_id>` |
| Favorite a media item | `python media_review.py --favorite <user_id> <media_id>` |
| Notifications for media | `python media_review.py --notification <media_id>` |

## Notifications (Observer pattern)

`add_review` publishes a `ReviewEvent` to a `ReviewSubject`. Observers:

- `FavoriteNotificationObserver` stores a notification for every user who favorited that media (the reviewer is excluded).
- `ConsoleReviewObserver` prints `[new review] ...` live in the CLI that submitted the review.

Whenever the CLI is invoked with `--user-id <id>`, that user's unread alerts are printed
(`[alert] New review for favorite ...`) and marked as read.

## Concurrency

- `--bulk-review` submits reviews through a pool of 5 worker threads.
- Several users (or one user, from several terminals) can run the CLI at the same time; each
  submission uses its own database connection.

## Bulk review CSV

The header is optional. Put comments containing commas in quotes.

```csv
media_id,rating,comment
12,5,"Great, worth watching"
```

## Tests

```
python -m pytest
```

## Logging

The application writes operational logs to stderr by default. Configure verbosity and
file output with environment variables:

```text
LOG_LEVEL=DEBUG
LOG_FILE=logs/media-review.log
```

`LOG_LEVEL` accepts standard Python levels such as `DEBUG`, `INFO`, `WARNING`, and
`ERROR`. When `LOG_FILE` is set, logs are also written to a 5 MB rotating file with
three backups.

## Documentation

The project documentation is built with MkDocs:

```text
mkdocs serve
mkdocs build
```

The generated documentation is written to `site/`.
