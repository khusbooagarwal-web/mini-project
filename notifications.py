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