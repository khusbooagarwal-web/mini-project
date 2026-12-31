# Logging

The application uses Python's standard `logging` package. Module loggers send
messages to the root logger, which is configured when the CLI starts.

## Log destination

By default, logs are written to stderr. Set `LOG_FILE` to add a rotating file:

```dotenv
LOG_FILE=logs/media-review.log
```

Each file is limited to 5 MB. Three backup files are retained.

## Log level

Set `LOG_LEVEL` to control verbosity:

```dotenv
LOG_LEVEL=DEBUG
```

Supported levels:

| Level | Use |
| --- | --- |
| `DEBUG` | Connection and cache-operation details |
| `INFO` | Successful user and review operations |
| `WARNING` | Validation failures and Redis outages |
| `ERROR` | Database connection failures and observer exceptions |

The default is `INFO`.

## Format

The default format is:

```text
%(asctime)s %(levelname)s %(name)s: %(message)s
```

Example:

```text
2026-12-29 22:30:00 INFO review_service: Added review id=9 media_id=2 user_id=3
```

## Security guidance

Avoid logging passwords or complete database URLs. The application does not print
`DATABASE_URL` or review-cache values in normal logs.
