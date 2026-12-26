"""TypedDict definitions for structured return values."""

from typing import TypedDict


class MovieTrailer(TypedDict):
    id: str
    link: str
    embed_url: str


class MovieDetailItem(TypedDict):
    type: str
    name: str
    slug: str
    url: str


class MovieExtendedDetails(TypedDict):
    country: list[str]
    studio: list[str]
    language: list[str]


class MovieGenreItem(TypedDict):
    type: str
    name: str
    slug: str
    url: str


class CastMember(TypedDict):
    name: str
    role_name: str | None
    slug: str
    url: str


class CrewMember(TypedDict):
    name: str
    slug: str
    url: str


class ReviewAuthor(TypedDict):
    username: str | None
    display_name: str | None


class PopularReview(TypedDict):
    user: ReviewAuthor
    likes: int | None
    link: str | None
    rating: float | None
    review: str | None
