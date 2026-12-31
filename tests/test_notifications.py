from unittest.mock import MagicMock, patch

from notifications import ReviewEvent, ReviewSubject
from review_service import ReviewInput, add_review

EVENT = ReviewEvent(review_id=1, media_id=2, user_id=3, rating=5, comment="Great")


def test_subject_notifies_attached_observers_until_detached():
    subject = ReviewSubject()
    observer = MagicMock()

    subject.attach(observer)
    subject.notify(EVENT)
    subject.detach(observer)
    subject.notify(EVENT)

    observer.update.assert_called_once_with(EVENT)


def test_failing_observer_does_not_block_others(capsys):
    subject = ReviewSubject()
    broken, working = MagicMock(), MagicMock()
    broken.update.side_effect = RuntimeError("boom")
    subject.attach(broken)
    subject.attach(working)

    subject.notify(EVENT)

    working.update.assert_called_once_with(EVENT)
    assert "failed: boom" in capsys.readouterr().err


def test_add_review_notifies_observers_and_invalidates_cache():
    connection = MagicMock()
    connection.__enter__.return_value = connection
    connection.__exit__.return_value = False
    connection.execute.return_value.fetchone.return_value = (9,)

    with (
        patch("review_service.get_connection", return_value=connection),
        patch("review_service.review_subject") as subject,
        patch("review_service.invalidate_reviews") as invalidate,
    ):
        review_id = add_review(
            ReviewInput(media_id=2, user_id=3, rating=5, comment="  Great ")
        )

    assert review_id == 9
    subject.notify.assert_called_once_with(
        ReviewEvent(review_id=9, media_id=2, user_id=3, rating=5, comment="Great")
    )
    invalidate.assert_called_once_with(2)
