"""
Watchlist module.
Provides the Watchlist class for accessing user watchlist data.
"""

import re

from letterboxdpy.core.encoder import SecretsEncoder
from letterboxdpy.core.exceptions import PrivateRouteError
from letterboxdpy.pages import user_watchlist
from letterboxdpy.types import ListMovieItem
from letterboxdpy.utils.utils_file import JsonFile


class Watchlist:
    """High-level interface for a user's Letterboxd watchlist."""

    class WatchlistPages:
        def __init__(self, username: str, sort_by: str | None = None) -> None:
            self.watchlist = user_watchlist.UserWatchlist(username, sort_by=sort_by)

    def __init__(self, username: str, sort_by: str | None = None) -> None:
        assert re.match("^[A-Za-z0-9_]+$", username), "Invalid author"

        self.username = username
        self.pages = self.WatchlistPages(self.username, sort_by=sort_by)
        self.sort_by = self.pages.watchlist.sort_by

        self.url = self.get_url()
        self.count = self.get_count()
        self.last_page = self.get_last_page(self.count)

        self._movies = None

    # Properties
    @property
    def movies(self) -> dict[str, ListMovieItem]:
        if self._movies is None:
            self._movies = self.get_movies()
        return self._movies

    # Magic Methods
    def __len__(self) -> int:
        return self.count

    def __str__(self) -> str:
        return JsonFile.stringify(
            self, indent=2, encoder=SecretsEncoder, secrets=["pages"]
        )

    def jsonify(self) -> dict:
        """Return the watchlist data serialized as a dictionary."""
        return JsonFile.parse(self.__str__()) or {}

    # Data Retrieval Methods
    def get_owner(self) -> str:
        """Return the username who owns this watchlist."""
        return self.pages.watchlist.get_owner()

    def get_url(self) -> str:
        """Return the canonical URL of this watchlist."""
        return self.pages.watchlist.url

    def get_count(self) -> int:
        """Return the total number of films in this watchlist."""
        return self.pages.watchlist.get_count()

    def get_last_page(self, count: int | None = None) -> int:
        """Return the last page number for this watchlist."""
        return self.pages.watchlist.get_last_page(count=count)

    def get_movies(
        self,
        sort_by: str | None = None,
        page: int | None = None,
        max_pages: int | None = None,
    ) -> dict[str, ListMovieItem]:
        """Fetch films in this watchlist with optional sorting and pagination."""
        return self.pages.watchlist.get_movies(
            sort_by=sort_by, page=page, max_pages=max_pages
        )


if __name__ == "__main__":
    import argparse

    from fastfingertips.terminal_utils import setup_encoding

    setup_encoding()

    parser = argparse.ArgumentParser(description="Fetch a user's watchlist.")
    parser.add_argument(
        "--user", "-u", help="Username to fetch watchlist for", required=False
    )
    args = parser.parse_args()

    username = args.user or input("Enter username: ").strip()

    while not username:
        username = input("Please enter a valid username: ").strip()

    print(f"Fetching watchlist for username: {username}")

    # Watchlist usage:
    watchlist_instance = Watchlist(username)
    print(watchlist_instance)
    try:
        print("URL:", watchlist_instance.url)
        print("Count:", watchlist_instance.count)
        print("Movies:", watchlist_instance.movies)
    except PrivateRouteError:
        print("Error: User's watchlist is private.")
