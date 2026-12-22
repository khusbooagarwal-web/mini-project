import pytest

from media import MediaFactory, Movie, Song, WebShow


@pytest.mark.parametrize(
    ("media_type", "expected_class", "expected_type"),
    [
        ("movie", Movie, "movie"),
        ("web_show", WebShow, "web_show"),
        ("song", Song, "song"),
    ],
)
def test_factory_creates_correct_media(media_type, expected_class, expected_type):
    media = MediaFactory.create(media_type, "  Example Title  ")

    assert isinstance(media, expected_class)
    assert media.media_type == expected_type
    assert media.title == "Example Title"


def test_factory_rejects_unsupported_media_type():
    with pytest.raises(ValueError, match="Unsupported media type"):
        MediaFactory.create("podcast", "Example Title")


def test_factory_rejects_blank_title():
    with pytest.raises(ValueError, match="Media title cannot be empty"):
        MediaFactory.create("movie", "   ")