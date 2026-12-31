# CLI usage

Run commands through `media_review.py`. Exactly one operation must be selected.
Use `--user-id` for operations that act on an existing user.

```text
python media_review.py --help
```

## Create a user

```text
python media_review.py --add-user alice
```

The username is trimmed and must not be empty or already exist.

## Add media

Supported media types are `movie`, `web_show`, and `song`.

```text
python media_review.py --add-media movie "Inception"
python media_review.py --add-media web_show "Severance"
python media_review.py --add-media song "Blinding Lights"
```

## List media

```text
python media_review.py --list
```

Output columns are media ID, media type, and title.

## Search media

Search is case-insensitive and accepts partial titles.

```text
python media_review.py --search "ince"
```

## Submit one review

```text
python media_review.py --user-id 3 --review 12 5 "Excellent"
```

Ratings must be integers from 1 through 5. The comment is trimmed.
The media and user IDs must already exist.

## Submit reviews concurrently from CSV

Provide a file name and user ID:

```text
python media_review.py --bulk-review reviews.csv 3
```

Alternatively, use `--user-id`:

```text
python media_review.py --user-id 3 --bulk-review reviews.csv
```

Rows are submitted with up to five worker threads. Returned IDs preserve input order.

## Bulk review CSV format

The header is optional. Comments containing commas should be quoted.

```csv
media_id,rating,comment
12,5,"Great, worth watching"
13,4,Enjoyable
```

Blank rows are ignored. Invalid row lengths and numeric values produce a clear
validation error.

## Show cached reviews

```text
python media_review.py --reviews 12
```

Cached data comes from Redis when available. Redis entries expire after five minutes.
If Redis is unavailable, reviews are loaded directly from PostgreSQL.

## Get top-rated media

```text
python media_review.py --top-rated
```

Only media with at least one review is included. Results are ordered by average
rating, with media title used as a tie-breaker.

## Get recommendations

```text
python media_review.py --recommend 3
```

The user is excluded from seeing media they have already reviewed. Remaining
media are ranked by average rating.

## Add a favorite

```text
python media_review.py --favorite 3 12
```

Favoriting the same media again has no duplicate effect.

## Show notifications

```text
python media_review.py --notification 12
```

This lists notifications associated with reviews of the supplied media ID.

When `--user-id` is supplied with any operation, unread alerts for that user are
automatically displayed and marked as read before the operation is executed.

```text
python media_review.py --user-id 3 --top-rated
```
