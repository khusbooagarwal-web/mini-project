# Testing

The project uses pytest.

## Run all tests

```text
python -m pytest
```

On systems where the `python` launcher is unavailable:

```text
py -3 -m pytest
```

## Test categories

- CLI argument and dispatch behavior
- Media factory creation
- Repository operations
- Review validation and bulk processing
- Redis cache success and outage behavior
- Observer notifications
- Logging configuration

## Run a targeted test file

```text
python -m pytest tests/test_notifications.py
```

## Run tests with verbose names

```text
python -m pytest -v
```

## Documentation validation

Build documentation with strict warning handling:

```text
python -m mkdocs build --strict
```
