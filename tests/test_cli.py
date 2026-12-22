import sys
from unittest.mock import patch
import pytest
from media_review import main
def test_notification_requires_user_id(capsys):
    with (
        patch("sys.argv", ["media_review.py", "--notification", "9"]),
        patch("media_review.get_notifications") as fetch,
    ):
        with pytest.raises(SystemExit) as error:
            main()

    assert error.value.code == 2
    assert "--notification requires --user-id" in capsys.readouterr().err
    fetch.assert_not_called()


def test_notification_passes_user_and_media_ids(capsys):
    notifications = [
        {
            "review_id": 17,
            "rating": 5,
            "comment": "Excellent",
            "created_at": "2026-12-22 12:00:00",
        }
    ]

    with (
        patch(
            "sys.argv",
            ["media_review.py", "--notification", "9", "--user-id", "4"],
        ),
        patch("media_review.get_notifications", return_value=notifications) as fetch,
    ):
        main()

    fetch.assert_called_once_with(4, 9)
    output = capsys.readouterr().out
    assert "REVIEW_ID\tRATING\tCOMMENT\tCREATED_AT" in output
    assert "17\t5\tExcellent\t2026-12-22 12:00:00" in output

def test_reviews_option_displays_cached_reviews(capsys):
    reviews = [
        {
            "id": 8,
            "user_id": 2,
            "rating": 5,
            "comment": "Great",
            "created_at": "2026-12-22 10:00:00",
        }
    ]

    with (
        patch("sys.argv", ["media_review.py", "--reviews", "4"]),
        patch("media_review.get_cached_media_reviews", return_value=reviews) as fetch,
    ):
        main()

    fetch.assert_called_once_with(4)
    output = capsys.readouterr().out
    assert "REVIEW_ID\tUSER_ID\tRATING\tCOMMENT\tCREATED_AT" in output
    assert "8\t2\t5\tGreat\t2026-12-22 10:00:00" in output