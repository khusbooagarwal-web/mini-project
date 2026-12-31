# Media Review CLI

A command-line application for creating users and media records, submitting reviews,
generating recommendations, managing favorites, and delivering review notifications.

## Project overview

- Python command-line interface
- PostgreSQL persistence through `psycopg`
- Redis review-cache with a database fallback
- Factory pattern for media creation
- Observer pattern for notifications
- `ThreadPoolExecutor` for concurrent CSV review submission
- Python `logging` with console and rotating-file output
- pytest test suite
- MkDocs documentation

## Documentation map

- [Setup](setup.md): environment, database, Redis, and documentation commands
- [Usage](usage.md): every CLI operation and example output
- [Architecture](architecture.md): modules, data flow, and design patterns
- [Database](database.md): schema, relationships, constraints, and indexes
- [Logging](logging.md): levels, environment variables, formatting, and file rotation
- [Testing](testing.md): test categories and validation commands
- [Troubleshooting](troubleshooting.md): common setup and runtime problems
