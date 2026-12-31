# Troubleshooting

## `DATABASE_URL is missing`

Create `.env` and set `DATABASE_URL`, or export it in the current shell:

```text
$env:DATABASE_URL="postgresql://postgres:password@localhost:5432/media_review_db"
```

## PostgreSQL connection errors

Check that:

- PostgreSQL is running
- The database exists
- The username and password are correct
- The host and port are reachable
- The database schema has been applied

## Redis connection errors

Redis is optional. If the server is unavailable, the application logs a warning
and falls back to PostgreSQL. To use Redis, start it and verify `REDIS_HOST`,
`REDIS_PORT`, and `REDIS_DB`.

## `py` or `python` is not recognized

Use an available Python launcher:

```text
py -3
python3
```

Otherwise, add Python to the Windows `PATH` or use the project virtual environment.

## Missing packages

Install the full requirements:

```text
python -m pip install -r requirements.txt
```

## MkDocs command is not recognized

Install the requirements and run MkDocs through the Python module:

```text
python -m pip install -r requirements.txt
python -m mkdocs serve
```

## MkDocs strict build warnings

Run:

```text
python -m mkdocs build --strict
```

Resolve broken links or invalid navigation entries reported by MkDocs.
