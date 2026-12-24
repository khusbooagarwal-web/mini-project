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