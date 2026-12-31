import sys
import threading
import logging
from dataclasses import dataclass
from typing import Protocol

from db import get_connection

logger = logging.getLogger(__name__)


def notify_favorites(media_id: int, review_id: int) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO notifications (user_id, review_id)
            SELECT user_id, %s
            FROM favorites
            WHERE media_id = %s
              AND user_id <> (SELECT user_id FROM reviews WHERE id = %s)
            ON CONFLICT (user_id, review_id) DO NOTHING
            """,
            (review_id, media_id, review_id),
        )


def get_notifications(media_id: int) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT n.user_id, r.id, r.rating, r.comment,
                   r.created_at, n.read_at
            FROM notifications AS n
            JOIN reviews AS r ON r.id = n.review_id
            WHERE r.media_id = %s
            ORDER BY r.created_at DESC
            """,
            (media_id,),
        ).fetchall()

    return [
        {
            "user_id": row[0],
            "review_id": row[1],
            "rating": row[2],
            "comment": row[3],
            "created_at": row[4],
            "read_at": row[5],
        }
        for row in rows
    ]


def pop_unread_notifications(user_id: int) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            WITH updated AS (
                UPDATE notifications
                SET read_at = NOW()
                WHERE user_id = %s AND read_at IS NULL
                RETURNING review_id
            )
            SELECT r.id, r.media_id, m.title, r.rating, r.comment
            FROM updated AS u
            JOIN reviews AS r ON r.id = u.review_id
            JOIN media AS m ON m.id = r.media_id
            ORDER BY r.created_at
            """,
            (user_id,),
        ).fetchall()

    return [
        {
            "review_id": row[0],
            "media_id": row[1],
            "title": row[2],
            "rating": row[3],
            "comment": row[4],
        }
        for row in rows
    ]


@dataclass(frozen=True)
class ReviewEvent:
    review_id: int
    media_id: int
    user_id: int
    rating: int
    comment: str


class ReviewObserver(Protocol):
    def update(self, event: ReviewEvent) -> None: ...


class ReviewSubject:
    def __init__(self) -> None:
        self._observers: list[ReviewObserver] = []
        self._lock = threading.Lock()

    def attach(self, observer: ReviewObserver) -> None:
        with self._lock:
            if observer not in self._observers:
                self._observers.append(observer)

    def detach(self, observer: ReviewObserver) -> None:
        with self._lock:
            if observer in self._observers:
                self._observers.remove(observer)

    def notify(self, event: ReviewEvent) -> None:
        with self._lock:
            observers = list(self._observers)

        for observer in observers:
            try:
                observer.update(event)
            except Exception as error:  # one failing observer must not block others
                logger.exception("Observer %s failed", type(observer).__name__)
                print(f"Observer {type(observer).__name__} failed: {error}", file=sys.stderr)


@dataclass(frozen=True)
class FavoriteNotificationObserver:
    """Stores a notification for every user who favorited the reviewed media."""

    def update(self, event: ReviewEvent) -> None:
        notify_favorites(event.media_id, event.review_id)


@dataclass(frozen=True)
class ConsoleReviewObserver:
    """Prints new review alerts to the CLI as they happen."""

    def update(self, event: ReviewEvent) -> None:
        print(
            f"[new review] media {event.media_id}: review {event.review_id} "
            f"by user {event.user_id} rated {event.rating}/5 - {event.comment}"
        )


review_subject = ReviewSubject()
review_subject.attach(FavoriteNotificationObserver())