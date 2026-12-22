from unittest.mock import MagicMock, patch

import pytest

from media import MediaFactory
from repository import add_media, create_user, list_media


@pytest.fixture
def connection():
    fake_connection = MagicMock()
    fake_connection.__enter__.return_value = fake_connection
    fake_connection.__exit__.return_value = False
    return fake_connection


def test_create_user_strips_username(connection):
    connection.execute.return_value.fetchone.return_value = (7,)

    with patch("repository.get_connection", return_value=connection):
        user_id = create_user("  alice  ")

    assert user_id == 7
    assert connection.execute.call_args.args[1] == ("alice",)


def test_create_user_rejects_blank_username():
    with patch("repository.get_connection") as get_connection:
        with pytest.raises(ValueError, match="Username cannot be empty"):
            create_user("   ")

    get_connection.assert_not_called()


def test_add_media_saves_factory_media(connection):
    connection.execute.return_value.fetchone.return_value = (12,)
    media = MediaFactory.create("web_show", "Example Show")

    with patch("repository.get_connection", return_value=connection):
        media_id = add_media(media)

    assert media_id == 12
    assert connection.execute.call_args.args[1] == ("Example Show", "web_show")


def test_list_media_returns_catalog_rows(connection):
    expected = [(1, "Example Movie", "movie"), (2, "Example Song", "song")]
    connection.execute.return_value.fetchall.return_value = expected

    with patch("repository.get_connection", return_value=connection):
        rows = list_media()

    assert rows == expected