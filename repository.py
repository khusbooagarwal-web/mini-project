import logging

import psycopg

from db import get_connection
from media import Media

logger = logging.getLogger(__name__)


def create_user(username: str) -> int:
    cleaned_username = username.strip()
    if not cleaned_username:
        raise ValueError("Username cannot be empty.")

    try:
        with get_connection() as connection:
            row = connection.execute(
                "INSERT INTO users (username) VALUES (%s) RETURNING id",
                (cleaned_username,),
            ).fetchone()
    except psycopg.errors.UniqueViolation as error:
        logger.warning("Attempt to create duplicate username: %s", cleaned_username)
        raise ValueError(f"Username '{cleaned_username}' already exists.") from error

    if row is None:
        raise RuntimeError("Creating the user did not return an ID.")
    logger.info("Created user id=%s", row[0])
    return row[0]


def add_media(media: Media) -> int:
    with get_connection() as connection:
        row = connection.execute(
            """
            INSERT INTO media (title, media_type)
            VALUES (%s, %s)
            RETURNING id
            """,
            (media.title, media.media_type),
        ).fetchone()

    if row is None:
        raise RuntimeError("Adding media did not return an ID.")
    return row[0]


def list_media() -> list[tuple[int, str, str]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, media_type
            FROM media
            ORDER BY title, id
            """
        ).fetchall()

    return rows
def search_media(title: str) -> list[tuple[int, str, str]]:
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValueError("Search title cannot be empty.")

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, media_type
            FROM media
            WHERE title ILIKE %s
            ORDER BY title, id
            """,
            (f"%{cleaned_title}%",),
        ).fetchall()

    return rows


def get_top_rated(limit: int = 10) -> list[tuple[int, str, str, float]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT m.id, m.title, m.media_type,
                   ROUND(AVG(r.rating)::numeric, 2)::float AS average_rating
            FROM media AS m
            JOIN reviews AS r ON r.media_id = m.id
            GROUP BY m.id, m.title, m.media_type
            ORDER BY average_rating DESC, m.title
            LIMIT %s
            """,
            (limit,),
        ).fetchall()

    return rows


def get_recommendations(user_id: int, limit: int = 10) -> list[tuple[int, str, str, float]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT m.id, m.title, m.media_type,
                   ROUND(AVG(r.rating)::numeric, 2)::float AS average_rating
            FROM media AS m
            JOIN reviews AS r ON r.media_id = m.id
            LEFT JOIN reviews AS own
              ON own.media_id = m.id AND own.user_id = %s
            WHERE own.id IS NULL
            GROUP BY m.id, m.title, m.media_type
            ORDER BY average_rating DESC, m.title
            LIMIT %s
            """,
            (user_id, limit),
        ).fetchall()

    return rows


def add_favorite(user_id: int, media_id: int) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO favorites (user_id, media_id)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING
            """,
            (user_id, media_id),
        )
def get_reviews(media_id: int) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT r.id, r.user_id, r.rating, r.comment, r.created_at
            FROM reviews AS r
            WHERE r.media_id = %s
            ORDER BY r.created_at DESC
            """,
            (media_id,),
        ).fetchall()

    return [
        {
            "id": row[0],
            "user_id": row[1],
            "rating": row[2],
            "comment": row[3],
            "created_at": str(row[4]),
        }
        for row in rows
    ]