import sys
from unittest.mock import patch

from media_review import main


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