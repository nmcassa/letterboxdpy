import re

from letterboxdpy.constants.project import CURRENT_DAY, CURRENT_MONTH, CURRENT_YEAR
from letterboxdpy.core.encoder import SecretsEncoder
from letterboxdpy.list import List as LetterboxdList
from letterboxdpy.pages import (
    user_activity,
    user_diary,
    user_films,
    user_likes,
    user_lists,
    user_network,
    user_profile,
    user_reviews,
    user_tags,
    user_watchlist,
)
from letterboxdpy.types import (
    AvatarData,
    ListsCollection,
    UserDiaryResponse,
    UserFilmsResponse,
    UserReviewsResponse,
    WatchlistResponse,
)
from letterboxdpy.utils.utils_file import JsonFile


class User:
    """High-level interface for a Letterboxd member profile and pages."""

    class UserPages:
        def __init__(self, username: str) -> None:
            self.activity = user_activity.UserActivity(username)
            self.diary = user_diary.UserDiary(username)
            self.films = user_films.UserFilms(username)
            self.likes = user_likes.UserLikes(username)
            self.lists = user_lists.UserLists(username)
            self.network = user_network.UserNetwork(username)
            self.profile = user_profile.UserProfile(username)
            self.reviews = user_reviews.UserReviews(username)
            self.tags = user_tags.UserTags(username)
            self.watchlist = user_watchlist.UserWatchlist(username)

    def __init__(self, username: str) -> None:
        assert re.match("^[A-Za-z0-9_]+$", username), "Invalid username"

        self.username = username.lower()
        self.pages = self.UserPages(self.username)

        self.url = self.get_url()
        self.id = self.get_id()
        self.badge = self.get_badge()
        self.display_name = self.get_display_name()
        self.bio = self.get_bio()
        self.location = self.get_location()
        self.website = self.get_website()
        self.watchlist_length = self.get_watchlist_length()
        self.stats = self.get_stats()
        self.favorites = self.get_favorites()
        self.avatar = self.get_avatar()
        self.backdrop = self.get_backdrop()
        self.recent = {
            "watchlist": self.get_watchlist_recent(),
            "diary": self.get_diary_recent(),
        }

    def __str__(self) -> str:
        return JsonFile.stringify(
            self, indent=2, encoder=SecretsEncoder, secrets=["pages"]
        )

    def jsonify(self) -> dict:
        return JsonFile.parse(self.__str__()) or {}

    def get_activity(self) -> dict:
        """Fetch recent activity entries for this user."""
        return self.pages.activity.get_activity()

    def get_activity_following(self) -> dict:
        """Fetch recent activity entries from accounts this user follows."""
        return self.pages.activity.get_activity_following()

    def get_diary(
        self,
        year: int | None = None,
        month: int | None = None,
        day: int | None = None,
        page: int | None = None,
        fetch_runtime: bool = False,
        max_workers: int | None = None,
    ) -> UserDiaryResponse:
        """Fetch diary entries with optional date, page, and runtime filters."""
        return self.pages.diary.get_diary(
            year, month, day, page, fetch_runtime, max_workers
        )

    def get_diary_year(
        self,
        year: int = CURRENT_YEAR,
        fetch_runtime: bool = False,
        max_workers: int | None = None,
    ) -> UserDiaryResponse:
        """Fetch diary entries for a specific year."""
        return self.pages.diary.get_year(
            year, fetch_runtime=fetch_runtime, max_workers=max_workers
        )

    def get_diary_month(
        self,
        year: int = CURRENT_YEAR,
        month: int = CURRENT_MONTH,
        fetch_runtime: bool = False,
        max_workers: int | None = None,
    ) -> UserDiaryResponse:
        """Fetch diary entries for a specific year and month."""
        return self.pages.diary.get_month(
            year, month, fetch_runtime=fetch_runtime, max_workers=max_workers
        )

    def get_diary_day(
        self,
        year: int = CURRENT_YEAR,
        month: int = CURRENT_MONTH,
        day: int = CURRENT_DAY,
        fetch_runtime: bool = False,
        max_workers: int | None = None,
    ) -> UserDiaryResponse:
        """Fetch diary entries for a specific calendar day."""
        return self.pages.diary.get_day(
            year, month, day, fetch_runtime=fetch_runtime, max_workers=max_workers
        )

    def get_wrapped(
        self,
        year: int = CURRENT_YEAR,
        fetch_runtime: bool = False,
        max_workers: int | None = None,
    ) -> dict:
        """Compute yearly diary summary statistics for the given year."""
        return self.pages.diary.get_wrapped(
            year, fetch_runtime=fetch_runtime, max_workers=max_workers
        )

    def get_films(
        self,
        sort_by: str | None = None,
        page: int | None = None,
        max_pages: int | None = None,
    ) -> UserFilmsResponse:
        """Fetch films watched by this user with optional sorting and pagination."""
        return self.pages.films.get_films(
            sort_by=sort_by, page=page, max_pages=max_pages
        )

    def get_films_by_rating(
        self,
        rating: float | int,
        page: int | None = None,
        max_pages: int | None = None,
    ) -> UserFilmsResponse:
        """Fetch watched films matching a specific star rating (0.5-5.0)."""
        return self.pages.films.get_films_rated(rating, page=page, max_pages=max_pages)

    def get_films_not_rated(
        self,
        page: int | None = None,
        max_pages: int | None = None,
    ) -> UserFilmsResponse:
        """Fetch watched films that have not been rated."""
        return self.pages.films.get_films_not_rated(page=page, max_pages=max_pages)

    def get_genre_info(self) -> dict:
        """Fetch watched film counts grouped by genre."""
        return self.pages.films.get_genre_info()

    def get_liked_films(self) -> dict:
        """Fetch films liked by this user."""
        return self.pages.likes.get_liked_films()

    def get_liked_reviews(self) -> dict:
        """Fetch reviews liked by this user."""
        return self.pages.likes.get_liked_reviews()

    def get_liked_lists(self) -> dict:
        """Fetch lists liked by this user."""
        return self.pages.likes.get_liked_lists()

    def get_list(self, slug: str) -> LetterboxdList:
        """Return a `List` instance for the given list slug."""
        return LetterboxdList(self.username, slug)

    def get_lists(self) -> ListsCollection:
        """Fetch summaries of all public lists created by this user."""
        return self.pages.lists.get_lists()

    def get_following(self, page: int = 1, limit: int | None = None) -> dict:
        """Fetch accounts this user follows."""
        return self.pages.network.get_following(page=page, limit=limit)

    def get_followers(self, page: int = 1, limit: int | None = None) -> dict:
        """Fetch accounts following this user."""
        return self.pages.network.get_followers(page=page, limit=limit)

    def get_url(self) -> str:
        return self.pages.profile.url

    def get_id(self) -> int:
        return self.pages.profile.get_id()

    def get_badge(self) -> str | None:
        return self.pages.profile.get_badge()

    def get_display_name(self) -> str:
        return self.pages.profile.get_display_name()

    def get_bio(self) -> str | None:
        return self.pages.profile.get_bio()

    def get_location(self) -> str | None:
        return self.pages.profile.get_location()

    def get_website(self) -> str | None:
        return self.pages.profile.get_website()

    def get_watchlist_length(self) -> int:
        return self.pages.profile.get_watchlist_length()

    def get_stats(self) -> dict:
        return self.pages.profile.get_stats()

    def get_favorites(self) -> dict:
        return self.pages.profile.get_favorites()

    def get_avatar(self) -> AvatarData | None:
        return self.pages.profile.get_avatar()

    def get_backdrop(self) -> dict | None:
        return self.pages.profile.get_backdrop()

    def get_watchlist_recent(self) -> dict:
        return self.pages.profile.get_watchlist_recent()

    def get_diary_recent(self) -> dict:
        return self.pages.profile.get_diary_recent()

    def get_reviews(
        self,
        page: int | None = None,
        max_pages: int | None = None,
    ) -> UserReviewsResponse:
        """Fetch written reviews by this user with optional pagination."""
        return self.pages.reviews.get_reviews(page=page, max_pages=max_pages)

    def get_user_tags(self) -> dict:
        return self.pages.tags.get_user_tags()

    def get_watchlist_count(self) -> int:
        return self.pages.watchlist.get_count()

    def get_watchlist_movies(self) -> dict:
        return self.pages.watchlist.get_movies()

    def get_watchlist(self, filters: dict | None = None) -> WatchlistResponse:
        return self.pages.watchlist.get_watchlist(filters)


if __name__ == "__main__":
    import argparse

    from fastfingertips.terminal_utils import setup_encoding

    setup_encoding()

    # Parse command-line arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", dest="user", help="Username to gather stats on")
    args = parser.parse_args()

    # Extract username from command-line arguments or prompt user for input
    username = args.user or ""

    # Keep prompting user until a valid username is provided
    while not len(username.strip()):
        username = input("Enter username: ")

    # Display the username being processed
    print(f"Processing username: {username}")

    # Initialize a User instance with the provided username
    user_instance = User(username)

    # Print user instance(profile) data
    print(user_instance)

    # Iterate over user's film data and print each movie
    for item in user_instance.get_films()["movies"].items():
        print(item)
