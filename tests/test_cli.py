import sys
from unittest.mock import patch

import pytest

from media_review import main


def test_review_requires_user_id():
    with patch("sys.argv", ["media_review.py", "--review", "1", "5", "Good"]):
        with pytest.raises(SystemExit):
            main()


def test_review_submits_with_user_id(capsys):
    argv = ["media_review.py", "--user-id", "3", "--review", "1", "5", "Good"]
    with (
        patch("sys.argv", argv),
        patch("media_review.pop_unread_notifications", return_value=[]),
        patch("media_review.add_review", return_value=11) as add,
    ):
        main()

    review = add.call_args.args[0]
    assert (review.media_id, review.user_id, review.rating) == (1, 3, 5)
    assert "Submitted review with ID: 11" in capsys.readouterr().out


def test_bulk_review_accepts_file_and_user_id(capsys):
    with (
        patch("sys.argv", ["media_review.py", "--bulk-review", "reviews.csv", "3"]),
        patch("media_review.read_bulk_review_file", return_value=["r"]) as read,
        patch("media_review.add_bulk_reviews", return_value=[1]),
    ):
        main()

    read.assert_called_once_with("reviews.csv", 3)
    assert "Submitted review IDs: 1" in capsys.readouterr().out


def test_pending_alerts_are_shown_when_cli_is_invoked(capsys):
    alerts = [
        {"review_id": 5, "media_id": 2, "title": "Inception", "rating": 4, "comment": "Nice"}
    ]
    with (
        patch("sys.argv", ["media_review.py", "--user-id", "3", "--top-rated"]),
        patch("media_review.pop_unread_notifications", return_value=alerts),
        patch("media_review.get_top_rated", return_value=[]),
    ):
        main()

    assert "[alert] New review for favorite 'Inception' (media 2): 4/5 - Nice" in (
        capsys.readouterr().out
    )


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