"""TypedDict definitions for structured return values."""

from typing import Any, Literal, TypedDict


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


class SearchResultDirector(TypedDict):
    name: str
    slug: str
    url: str


class SearchOwner(TypedDict):
    username: str | None
    display_name: str
    url: str


class SearchMovieSummary(TypedDict):
    title: str
    url: str
    slug: str
    year: int | None


class SearchAuthor(TypedDict):
    url: str
    name: str


class SearchPopularMovie(TypedDict):
    url: str
    title: str


class SearchFilmResult(TypedDict):
    type: Literal["film"]
    slug: str
    title: str
    year: int | None
    url: str
    directors: list[SearchResultDirector] | None


class SearchReviewResult(TypedDict):
    type: Literal["review"]
    url: str
    rating: float | None
    liked: bool
    likes: int | None
    text: str
    full_text: bool
    owner: SearchOwner
    movie: SearchMovieSummary


class SearchListResult(TypedDict):
    type: Literal["list"]
    url: str
    slug: str
    title: str
    films: int | None
    likes: int
    comments: int
    text: str | None
    owner: SearchOwner


class SearchStoryResult(TypedDict):
    type: Literal["story"]
    url: str
    title: str
    description: str | None
    author: SearchAuthor


class SearchCastCrewResult(TypedDict):
    type: str
    name: str
    slug: str
    url: str
    popular_movies: list[SearchPopularMovie]


class SearchMemberResult(TypedDict):
    type: Literal["member"]
    url: str
    username: str
    display_name: str
    badge: str | None
    avatar: "AvatarData"


class SearchTagResult(TypedDict):
    type: Literal["tag"]
    tag: str
    url: str


class SearchArticleResult(TypedDict):
    type: Literal["article"]
    url: str
    slug: str
    date: str | None
    title: str
    teaser: str
    author: SearchAuthor


class SearchEpisodeResult(TypedDict):
    type: Literal["episode"]
    url: str
    title: str


SearchResultItem = (
    SearchFilmResult
    | SearchReviewResult
    | SearchListResult
    | SearchStoryResult
    | SearchCastCrewResult
    | SearchMemberResult
    | SearchTagResult
    | SearchArticleResult
    | SearchEpisodeResult
)


class SearchResponse(TypedDict):
    available: bool
    query: str
    filter: str
    end_page: int
    count: int
    results: list[dict[str, Any]]


class ListMovieItem(TypedDict):
    slug: str | None
    name: str
    year: int | None
    url: str


class ListMetaData(TypedDict):
    url: str | None
    title: str | None
    owner: str | None
    list_id: str | None
    is_available: bool
    error: str | None


class WatchlistMovieItem(ListMovieItem):
    page: int
    no: int


class WatchlistResponse(TypedDict):
    available: bool
    count: int
    last_page: int | None
    filters: dict[str, Any] | None
    sort_by: str | None
    data: dict[str, WatchlistMovieItem]


class ListSummaryItem(TypedDict):
    title: str
    slug: str | None
    description: str
    url: str
    count: int
    likes: int
    comments: int


class ListsCollection(TypedDict):
    limit: bool
    count: int
    last_page: int
    lists: dict[str, ListSummaryItem]


class MovieReviewAuthor(TypedDict):
    username: str | None
    display_name: str | None
    link: str | None


class MovieReviewContent(TypedDict):
    content: str | None
    spoiler: bool


class MovieReviewItem(TypedDict):
    user: MovieReviewAuthor
    rating: float | None
    review: MovieReviewContent
    date: str | None


class MovieReviewsResponse(TypedDict):
    available: bool
    count: int
    last_page: int
    reviews: dict[str, MovieReviewItem]


class MovieReviewsByRatingResponse(TypedDict):
    available: bool
    count: int
    rating: float
    reviews: list[MovieReviewItem]


class UserFilmItem(ListMovieItem):
    id: str
    rating: float | None
    liked: bool


class UserFilmsResponse(TypedDict, total=False):
    movies: dict[str, UserFilmItem]
    count: int
    liked_count: int
    rating_count: int
    liked_percentage: float
    rating_percentage: float
    rating_average: float


class DiaryActions(TypedDict):
    rewatched: bool
    rating: float | None
    liked: bool
    reviewed: bool


class DiaryPageInfo(TypedDict):
    url: str
    no: int


class DiaryEntry(TypedDict):
    name: str
    slug: str | None
    id: str | None
    release: int | None
    runtime: int | None
    actions: DiaryActions
    date: str | None
    page: DiaryPageInfo


class UserDiaryResponse(TypedDict, total=False):
    entries: dict[str, DiaryEntry]
    count: int
    last_page: int


class UserReviewMovie(TypedDict):
    name: str
    slug: str | None
    id: str
    release: int | None
    link: str


class UserReviewItem(TypedDict):
    movie: UserReviewMovie
    type: str
    no: int
    link: str
    rating: float | None
    review: MovieReviewContent
    date: str | None
    page: int


class UserReviewsResponse(TypedDict, total=False):
    reviews: dict[str, UserReviewItem]
    count: int
    last_page: int


class AvatarData(TypedDict):
    exists: bool
    upscaled: bool
    url: str


class NetworkPerson(TypedDict):
    username: str
    name: str
    url: str
    avatar: AvatarData
    followers: int | None
    following: int | None
    watched: int | None
    lists: int | None
    likes: int | None


class UserTagItem(TypedDict):
    name: str
    title: str
    slug: str | None
    link: str
    count: int
    no: int


class UserTagSection(TypedDict):
    tags: dict[str, UserTagItem]
    count: int
