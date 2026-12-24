import threading
from unittest.mock import patch

from review_service import (
    ReviewInput,
    add_bulk_reviews,
    read_bulk_review_file,
)


def test_bulk_reader_accepts_header_and_quoted_comma_comment(tmp_path):
    file_path = tmp_path / "reviews.csv"
    file_path.write_text(
        'media_id,rating,comment\n12,5,"Great, worth watching"\n',
        encoding="utf-8",
    )

    assert read_bulk_review_file(str(file_path), user_id=4) == [
        ReviewInput(
            media_id=12,
            user_id=4,
            rating=5,
            comment="Great, worth watching",
        )
    ]

def test_bulk_reviews_run_concurrently_and_preserve_input_order():
    reviews = [
        ReviewInput(media_id=media_id, user_id=4, rating=5, comment="Test")
        for media_id in range(1, 6)
    ]
    all_workers_started = threading.Barrier(len(reviews))
    worker_ids = set()
    worker_ids_lock = threading.Lock()

    def fake_add_review(review):
        with worker_ids_lock:
            worker_ids.add(threading.get_ident())

        all_workers_started.wait(timeout=5)
        return review.media_id

    with patch("review_service.add_review", side_effect=fake_add_review):
        result = add_bulk_reviews(reviews)

    assert len(worker_ids) == 5
    assert result == [1, 2, 3, 4, 5]
def test_bulk_reader_accepts_rows_without_header(tmp_path):
    file_path = tmp_path / "reviews.csv"
    file_path.write_text("12,5,Excellent\n", encoding="utf-8")

    assert read_bulk_review_file(str(file_path), user_id=4) == [
        ReviewInput(
            media_id=12,
            user_id=4,
            rating=5,
            comment="Excellent",
        )
    ]