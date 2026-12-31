import os
import logging

import psycopg
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


def get_connection() -> psycopg.Connection:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        logger.error("DATABASE_URL is missing from the environment")
        raise RuntimeError("DATABASE_URL is missing from the environment.")

    try:
        connection = psycopg.connect(database_url)
        logger.debug("Database connection established")
        return connection
    except psycopg.Error:
        logger.exception("Failed to connect to the database")
        raise