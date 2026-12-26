import re

from letterboxdpy.core.encoder import SecretsEncoder
from letterboxdpy.pages import user_list
from letterboxdpy.types import ListMetaData, ListMovieItem
from letterboxdpy.utils.utils_file import JsonFile


class List:
    """High-level interface for a public Letterboxd user list."""

    class ListPages:
        def __init__(
            self, username: str, slug: str, sort_by: str | None = None
        ) -> None:
            self.list = user_list.UserList(username, slug, sort_by=sort_by)

    @classmethod
    def from_url(cls, url: str, sort_by: str | None = None) -> "List":
        """Initialize List directly from a full Letterboxd list URL or boxd.it short URL."""
        from letterboxdpy.utils.utils_url import parse_list_url

        username, slug = parse_list_url(url)
        return cls(username, slug, sort_by=sort_by)

    def __init__(self, username: str, slug: str, sort_by: str | None = None) -> None:
        assert re.match("^[A-Za-z0-9_]+$", username), "Invalid author"

        self.username = username.lower()
        self.slug = slug
        self.pages = self.ListPages(self.username, self.slug, sort_by=sort_by)
        self.sort_by = self.pages.list.sort_by

        # one line contents
        self.list_id = self.get_list_id()
        self.title = self.get_title()
        self.author = self.get_author()
        self.url = self.get_url()
        self.count = self.get_count()
        self.last_page = self.get_last_page()
        self.date_created = self.get_date_created()
        self.date_updated = self.get_date_updated()

        # long contents
        self.description = self.get_description()
        self.tags = self.get_tags()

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

    def __getattr__(self, name):
        if not object.__getattribute__(self, name):
            raise AttributeError(
                f"'{self.__class__.__name__}' object has no attribute '{name}'"
            )

        method = object.__getattribute__(self, name)
        if callable(method):
            return method
        else:
            raise TypeError(
                f"'{self.__class__.__name__}' object attribute '{name}' is not callable"
            )

    def __getitem__(self, key: str):
        try:
            return object.__getattribute__(self, key)
        except AttributeError:
            raise KeyError(
                f"'{self.__class__.__name__}' object has no key '{key}'"
            ) from None

    def __str__(self) -> str:
        return JsonFile.stringify(
            self, indent=2, encoder=SecretsEncoder, secrets=["pages"]
        )

    def jsonify(self) -> dict:
        """Return the list data serialized as a dictionary."""
        return JsonFile.parse(self.__str__()) or {}

    # Data Retrieval Methods
    def get_url(self) -> str:
        return self.pages.list.url

    def get_title(self) -> str | None:
        return self.pages.list.get_title()

    def get_author(self) -> str | None:
        return self.pages.list.get_author()

    def get_description(self) -> str | None:
        return self.pages.list.get_description()

    def get_date_created(self) -> str | None:
        return self.pages.list.get_date_created()

    def get_date_updated(self) -> str | None:
        return self.pages.list.get_date_updated()

    def get_tags(self) -> list[str]:
        """Fetch tags associated with this list."""
        return self.pages.list.get_tags()

    def get_movies(
        self,
        sort_by: str | None = None,
        page: int | None = None,
        max_pages: int | None = None,
    ) -> dict[str, ListMovieItem]:
        """Fetch movies contained in this list with optional sorting and pagination."""
        return self.pages.list.get_movies(
            sort_by=sort_by, page=page, max_pages=max_pages
        )

    def get_count(self) -> int:
        """Return the total number of movies in this list."""
        return self.pages.list.get_count()

    def get_last_page(self) -> int:
        """Return the last page number for this list."""
        return self.pages.list.get_last_page()

    def get_list_id(self) -> str | None:
        """Return the numeric Letterboxd list identifier."""
        return self.pages.list.get_list_id()

    def get_list_meta(self, url: str) -> ListMetaData:
        """Fetch metadata for the list at the specified URL."""
        return self.pages.list.get_list_meta(url)


if __name__ == "__main__":
    from fastfingertips.terminal_utils import setup_encoding

    setup_encoding()

    # user list usage:
    list_instance = List("nmcassa", "def-con-movie-list")
    movies = list_instance.movies
    assert len(movies) == list_instance.count, "Count mismatch"

    print(list_instance)
    print("url:", list_instance.url)
    print("title:", list_instance.title)
    print("author:", list_instance.author)
    print("description:", list_instance.description)
    print("created:", list_instance.date_created)
    print("updated:", list_instance.date_updated)
    print("tags:", list_instance.tags)
    print("count:", list_instance.count)
    print("list_id:", list_instance.list_id)
    print("movies:", movies)
