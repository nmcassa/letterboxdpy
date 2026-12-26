from letterboxdpy.core.encoder import SecretsEncoder
from letterboxdpy.pages import (
    movie_lists,
    movie_members,
    movie_profile,
    movie_reviews,
    movie_similar,
)
from letterboxdpy.types import (
    CastMember,
    CrewMember,
    ListsCollection,
    MovieDetailItem,
    MovieExtendedDetails,
    MovieGenreItem,
    MovieReviewsByRatingResponse,
    MovieReviewsResponse,
    MovieTrailer,
    PopularReview,
)
from letterboxdpy.utils.utils_file import JsonFile


class Movie:
    """High-level interface for a Letterboxd film profile and subpages."""

    class MoviePages:
        def __init__(
            self,
            slug: str | None = None,
            *,
            tmdb: str | int | None = None,
            imdb: str | None = None,
        ) -> None:
            self.profile = movie_profile.MovieProfile(slug, tmdb=tmdb, imdb=imdb)
            self.lists = movie_lists.MovieLists(self.profile.slug)
            self.members = movie_members.MovieMembers(self.profile.slug)
            self.reviews = movie_reviews.MovieReviews(self.profile.slug)
            self.similar = movie_similar.MovieSimilar(self.profile.slug)

    @classmethod
    def from_tmdb(cls, tmdb_id: str | int) -> "Movie":
        """Initialize Movie using TMDB ID."""
        return cls(tmdb=tmdb_id)

    @classmethod
    def from_imdb(cls, imdb_id: str) -> "Movie":
        """Initialize Movie using IMDB ID."""
        return cls(imdb=imdb_id)

    def __init__(
        self,
        slug: str | None = None,
        *,
        tmdb: str | int | None = None,
        imdb: str | None = None,
    ) -> None:
        self.pages = self.MoviePages(slug, tmdb=tmdb, imdb=imdb)
        self.slug = self.pages.profile.slug

        self.url = self.get_url()

        # one line contents
        self.id = self.get_id()
        self.title = self.get_title()
        self.original_title = self.get_original_title()
        self.runtime = self.get_runtime()
        self.rating = self.get_rating()
        self.year = self.get_year()
        self.tmdb_link = self.get_tmdb_link()
        self.tmdb_id = str(tmdb) if tmdb else self.get_tmdb_id()
        self.imdb_link = self.get_imdb_link()
        self.imdb_id = str(imdb) if imdb else self.get_imdb_id()
        self.poster = self.get_poster()
        self.banner = self.get_banner()
        self.tagline = self.get_tagline()

        # long contents
        self.description = self.get_description()
        self.trailer = self.get_trailer()
        self.alternative_titles = self.get_alternative_titles()
        self.details = self.get_details()
        self.genres = self.get_genres()
        self.cast = self.get_cast()
        self.crew = self.get_crew()
        self.popular_reviews = self.get_popular_reviews()

    def __str__(self) -> str:
        return JsonFile.stringify(
            self, indent=2, encoder=SecretsEncoder, secrets=["pages"]
        )

    def jsonify(self) -> dict:
        """Return the movie data serialized as a dictionary."""
        return JsonFile.parse(self.__str__()) or {}

    # PROFILE PAGE
    def get_url(self) -> str:
        """Return the canonical Letterboxd URL for this film."""
        return self.pages.profile.url

    def get_id(self) -> str:
        """Return the numeric Letterboxd film identifier."""
        return self.pages.profile.get_id()

    def get_title(self) -> str | None:
        """Return the film's localized title."""
        return self.pages.profile.get_title()

    def get_original_title(self) -> str | None:
        return self.pages.profile.get_original_title()

    def get_runtime(self) -> int | None:
        return self.pages.profile.get_runtime()

    def get_rating(self) -> float | None:
        return self.pages.profile.get_rating()

    def get_year(self) -> int | None:
        return self.pages.profile.get_year()

    def get_tmdb_link(self) -> str | None:
        return self.pages.profile.get_tmdb_link()

    def get_tmdb_id(self) -> str | None:
        return self.pages.profile.get_tmdb_id()

    def get_imdb_link(self) -> str | None:
        return self.pages.profile.get_imdb_link()

    def get_imdb_id(self) -> str | None:
        return self.pages.profile.get_imdb_id()

    def get_poster(self) -> str | None:
        return self.pages.profile.get_poster()

    def get_banner(self) -> str | None:
        return self.pages.profile.get_banner()

    def get_tagline(self) -> str | None:
        return self.pages.profile.get_tagline()

    def get_description(self) -> str | None:
        return self.pages.profile.get_description()

    def get_trailer(self) -> MovieTrailer | None:
        return self.pages.profile.get_trailer()

    def get_alternative_titles(self) -> list[str] | None:
        return self.pages.profile.get_alternative_titles()

    def get_details(self) -> list[MovieDetailItem]:
        """Return structured film details (countries, studios, languages)."""
        return self.pages.profile.get_details()

    def get_genres(self) -> list[MovieGenreItem]:
        """Return genres associated with this film."""
        return self.pages.profile.get_genres()

    def get_cast(self) -> list[CastMember]:
        """Return cast members and their roles."""
        return self.pages.profile.get_cast()

    def get_crew(self) -> dict[str, list[CrewMember]]:
        """Return crew members grouped by role."""
        return self.pages.profile.get_crew()

    def get_popular_reviews(self) -> list[PopularReview]:
        """Return popular reviews displayed on the film's main page."""
        return self.pages.profile.get_popular_reviews()

    def get_details_from_details(self) -> MovieExtendedDetails:
        return self.pages.profile.get_extended_details()

    # LISTS PAGE
    def get_lists(self) -> ListsCollection:
        """Fetch popular lists containing this film."""
        return self.pages.lists.get_lists()

    # MEMBERS PAGE
    def get_watchers_stats(self) -> dict[str, int | None]:
        """Fetch member engagement counts (watches, lists, likes, reviews)."""
        return self.pages.members.get_watchers_stats()

    # REVIEWS PAGE
    def get_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsResponse:
        """Fetch reviews for this film."""
        return self.pages.reviews.get_reviews(page=page, max_pages=max_pages)

    def get_recent_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsResponse:
        return self.pages.reviews.get_recent_reviews(page=page, max_pages=max_pages)

    def get_all_popular_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsResponse:
        return self.pages.reviews.get_all_popular_reviews(
            page=page, max_pages=max_pages
        )

    def get_reviews_by_rating(
        self, rating: float, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsByRatingResponse:
        """Fetch reviews for this film filtered by star rating."""
        return self.pages.reviews.get_reviews_by_rating(
            rating, page=page, max_pages=max_pages
        )

    # SIMILAR MOVIES
    def get_similar_movies(self) -> dict:
        """Fetch movies similar to this film."""
        return self.pages.similar.get_similar_movies()


if __name__ == "__main__":
    from fastfingertips.terminal_utils import setup_encoding

    setup_encoding()

    movie_instance = Movie("v-for-vendetta")  # 132 mins
    # movie_instance_2 = Movie("honk-2013") # 1 min
    # movie_instance_3 = Movie("logistics-2011") # 51420 mins

    # Test basic functionality
    print(f"Movie Title: {movie_instance.title}")
    print(f"Movie Year: {movie_instance.year}")
    print(f"Movie Runtime: {movie_instance.runtime} minutes")
    print(f"Movie Rating: {movie_instance.rating}")

    print(f"Movie Details: {movie_instance.details}")

    # Test individual methods without JSON serialization
    print("\n--- Details (from details page) ---")
    details_from_details = movie_instance.get_details_from_details()
    print(JsonFile.stringify(details_from_details, indent=2))

    print("\n--- Watchers Stats ---")
    watchers_stats = movie_instance.get_watchers_stats()
    print(JsonFile.stringify(watchers_stats, indent=2))
