from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class Media:
    title: str
    media_type: ClassVar[str]


@dataclass(frozen=True)
class Movie(Media):
    media_type: ClassVar[str] = "movie"


@dataclass(frozen=True)
class WebShow(Media):
    media_type: ClassVar[str] = "web_show"


@dataclass(frozen=True)
class Song(Media):
    media_type: ClassVar[str] = "song"


class MediaFactory:
    _media_classes: dict[str, type[Media]] = {
        "movie": Movie,
        "web_show": WebShow,
        "song": Song,
    }

    @classmethod
    def create(cls, media_type: str, title: str) -> Media:
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("Media title cannot be empty.")

        try:
            media_class = cls._media_classes[media_type]
        except KeyError as error:
            raise ValueError(f"Unsupported media type: {media_type}") from error

        return media_class(title=cleaned_title)