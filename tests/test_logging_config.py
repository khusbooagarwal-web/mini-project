import logging

from logging_config import configure_logging


def test_configure_logging_honors_log_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.delenv("LOG_FILE", raising=False)

    logger = configure_logging()

    assert logger.name == "media_review"
    assert logging.getLogger().level == logging.DEBUG


def test_configure_logging_adds_rotating_file_handler(tmp_path, monkeypatch):
    log_file = tmp_path / "logs" / "media-review.log"
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    monkeypatch.setenv("LOG_FILE", str(log_file))

    configure_logging()
    logging.getLogger("logging_test").warning("test warning")

    assert log_file.exists()
