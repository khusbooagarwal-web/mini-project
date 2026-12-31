from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
import csv
import logging

import psycopg

from db import get_connection
from redis_cache import cache_reviews, get_cached_reviews, invalidate_reviews
from repository import get_reviews
from notifications import ReviewEvent, review_subject

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ReviewInput:
    media_id: int
    user_id: int
    rating: int
    comment: str


def add_review(review: ReviewInput) -> int:
    if not 1 <= review.rating <= 5:
        logger.warning("Rejected review with invalid rating=%s", review.rating)
        raise ValueError("Rating must be between 1 and 5.")

    comment = review.comment.strip()

    try:
        with get_connection() as connection:
            row = connection.execute(
                """
                INSERT INTO reviews (user_id, media_id, rating, comment)
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (review.user_id, review.media_id, review.rating, comment),
            ).fetchone()
    except psycopg.errors.ForeignKeyViolation as error:
        logger.warning(
            "Review references unknown user_id=%s or media_id=%s",
            review.user_id,
            review.media_id,
        )
        raise ValueError("Unknown user ID or media ID.") from error

    if row is None:
        raise RuntimeError("Review submission did not return an ID.")

    review_subject.notify(
        ReviewEvent(
            review_id=row[0],
            media_id=review.media_id,
            user_id=review.user_id,
            rating=review.rating,
            comment=comment,
        )
    )
    invalidate_reviews(review.media_id)
    logger.info(
        "Added review id=%s media_id=%s user_id=%s",
        row[0],
        review.media_id,
        review.user_id,
    )
    return row[0]


def add_bulk_reviews(reviews: Iterable[ReviewInput]) -> list[int]:
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(add_review, review) for review in reviews]
        return [future.result() for future in futures]


def read_bulk_review_file(
    file_name: str,
    user_id: int,
) -> list[ReviewInput]:
    path = Path(file_name)
    reviews: list[ReviewInput] = []
    first_nonempty_row = True

    with path.open("r", encoding="utf-8-sig", newline="") as review_file:
        reader = csv.reader(review_file, skipinitialspace=True, strict=True)

        try:
            for row in reader:
                line_number = reader.line_num
                if not row or all(not field.strip() for field in row):
                    continue

                parts = [field.strip() for field in row]
                if first_nonempty_row:
                    first_nonempty_row = False
                    if [part.casefold() for part in parts] == [
                        "media_id",
                        "rating",
                        "comment",
                    ]:
                        continue

                if len(parts) != 3:
                    raise ValueError(
                        f"Invalid row at line {line_number}: "
                        "expected media_id, rating, comment"
                    )

                try:
                    media_id = int(parts[0])
                    rating = int(parts[1])
                except ValueError as error:
                    raise ValueError(
                        f"Invalid numeric value at line {line_number}"
                    ) from error

                reviews.append(
                    ReviewInput(
                        media_id=media_id,
                        user_id=user_id,
                        rating=rating,
                        comment=parts[2],
                    )
                )
        except csv.Error as error:
            raise ValueError(
                f"Invalid CSV at line {reader.line_num}"
            ) from error

    return reviews

def get_cached_media_reviews(media_id: int) -> list[dict]:
    cached_reviews = get_cached_reviews(media_id)
    if cached_reviews is not None:
        return cached_reviews

    reviews = get_reviews(media_id)
    cache_reviews(media_id, reviews)
    return reviews