from unittest.mock import MagicMock, patch

from notifications import get_notifications


def test_get_notifications_filters_user_and_media_and_marks_read():
    connection = MagicMock()
    connection.__enter__.return_value = connection
    connection.execute.return_value.fetchall.return_value = [
        (17, 5, "Excellent", "2026-12-22 12:00:00")
    ]

    with patch("notifications.get_connection", return_value=connection):
        results = get_notifications(user_id=4, media_id=9)

    assert results == [
        {
            "review_id": 17,
            "rating": 5,
            "comment": "Excellent",
            "created_at": "2026-12-22 12:00:00",
        }
    ]

    select_query, select_params = connection.execute.call_args_list[0].args
    assert "n.user_id = %s" in select_query
    assert "r.media_id = %s" in select_query
    assert "n.read_at IS NULL" in select_query
    assert select_params == (4, 9)

    update_query, update_params = connection.execute.call_args_list[1].args
    assert "SET read_at = NOW()" in update_query
    assert update_params == (4, [17])


def test_get_notifications_does_not_update_when_none_are_unread():
    connection = MagicMock()
    connection.__enter__.return_value = connection
    connection.execute.return_value.fetchall.return_value = []

    with patch("notifications.get_connection", return_value=connection):
        results = get_notifications(user_id=4, media_id=9)

    assert results == []
    connection.execute.assert_called_once()