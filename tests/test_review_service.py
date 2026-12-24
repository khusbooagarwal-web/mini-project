import threading
from unittest.mock import patch

from review_service import ReviewInput, add_bulk_reviews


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