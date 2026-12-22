from db import get_connection


def notify_favorites(media_id: int, review_id: int) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO notifications (user_id, review_id)
            SELECT user_id, %s
            FROM favorites
            WHERE media_id = %s
            ON CONFLICT (user_id, review_id) DO NOTHING
            """,
            (review_id, media_id),
        )


def get_notifications(user_id: int, media_id: int) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT n.review_id, r.rating, r.comment, n.created_at
            FROM notifications AS n
            JOIN reviews AS r ON r.id = n.review_id
            WHERE n.user_id = %s
              AND r.media_id = %s
              AND n.read_at IS NULL
            ORDER BY n.created_at DESC, n.review_id DESC
            FOR UPDATE OF n
            """,
            (user_id, media_id),
        ).fetchall()

        review_ids = [row[0] for row in rows]
        if review_ids:
            connection.execute(
                """
                UPDATE notifications
                SET read_at = NOW()
                WHERE user_id = %s
                  AND review_id = ANY(%s)
                  AND read_at IS NULL
                """,
                (user_id, review_ids),
            )

    return [
        {
            "review_id": row[0],
            "rating": row[1],
            "comment": row[2],
            "created_at": row[3],
        }
        for row in rows
    ]