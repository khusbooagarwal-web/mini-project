# Setup

## Prerequisites

- Python 3.10 or later
- PostgreSQL
- Optional Redis server
- A PostgreSQL database for the application

## 1. Install dependencies

From the project directory:

```text
pip install -r requirements.txt
```

On Windows, activate the project virtual environment when one is available:

```text
.venv\Scripts\activate
```

## 2. Configure environment variables

Create `.env` from the example:

```text
copy .env.example .env
```

Set the PostgreSQL connection string:

```dotenv
DATABASE_URL=postgresql://postgres:replace_me@localhost:5432/media_review_db
```

The URL format is:

```text
postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE
```

Redis settings are optional:

```dotenv
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
```

Logging settings are also optional:

```dotenv
LOG_LEVEL=INFO
LOG_FILE=logs/media-review.log
```

See [Logging](logging.md) for supported levels and output behavior.

## 3. Create the database

Create the database in PostgreSQL, then apply the schema:

```text
psql -d media_review_db -f schema.sql
```

The schema creates users, media, reviews, favorites, notifications, constraints,
and indexes. It is not a migration system, so do not run it repeatedly against an
existing database unless the tables have been dropped or recreated.

## 4. Verify the installation

List the available media:

```text
python media_review.py --list
```

Run all tests:

```text
python -m pytest
```

## 5. Preview the documentation

```text
python -m mkdocs serve
```

Open `http://127.0.0.1:8000`. MkDocs reloads the site when documentation files change.

Build the static site:

```text
python -m mkdocs build
```

Generated files are placed in `site/`, which is excluded from Git.
