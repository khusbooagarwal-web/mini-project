from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from db import get_connection
from redis_cache import cache_reviews, get_cached_reviews, invalidate_reviews
from repository import get_reviews
from notifications import notify_favorites


@dataclass(frozen=True)
class ReviewInput:
    media_id: int
    user_id: int
    rating: int
    comment: str


def add_review(review: ReviewInput) -> int:
    if not 1 <= review.rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    comment = review.comment.strip()

    with get_connection() as connection:
        row = connection.execute(
            """
            INSERT INTO reviews (user_id, media_id, rating, comment)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (review.user_id, review.media_id, review.rating, comment),
        ).fetchone()

    if row is None:
        raise RuntimeError("Review submission did not return an ID.")

    notify_favorites(review.media_id, row[0])
    invalidate_reviews(review.media_id)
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

    with path.open("r", encoding="utf-8") as review_file:
        for line_number, line in enumerate(review_file, start=1):
            line = line.strip()
            if not line:
                continue

            parts = [part.strip() for part in line.split(",", 3)]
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

    return reviews

def get_cached_media_reviews(media_id: int) -> list[dict]:
    cached_reviews = get_cached_reviews(media_id)
    if cached_reviews is not None:
        return cached_reviews

    reviews = get_reviews(media_id)
    cache_reviews(media_id, reviews)
    return reviews