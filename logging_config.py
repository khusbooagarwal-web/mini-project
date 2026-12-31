import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


DEFAULT_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def configure_logging() -> logging.Logger:
    """Configure application logging once, with optional rotating file output."""
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    log_file = os.getenv("LOG_FILE")
    handler_names = {
        getattr(handler, "_media_review_handler", None)
        for handler in root_logger.handlers
    }

    if "console" not in handler_names:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler._media_review_handler = "console"
        console_handler.setFormatter(logging.Formatter(DEFAULT_FORMAT))
        root_logger.addHandler(console_handler)
    else:
        for handler in root_logger.handlers:
            if getattr(handler, "_media_review_handler", None) == "console":
                handler.setLevel(level)

    if log_file and "file" not in handler_names:
        path = Path(log_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(path, maxBytes=5_000_000, backupCount=3)
        file_handler.setLevel(level)
        file_handler._media_review_handler = "file"
        file_handler.setFormatter(logging.Formatter(DEFAULT_FORMAT))
        root_logger.addHandler(file_handler)

    return logging.getLogger("media_review")
