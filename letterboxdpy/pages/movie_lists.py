from letterboxdpy.constants.project import DOMAIN
from letterboxdpy.types import ListsCollection
from letterboxdpy.utils.lists_extractor import ListsExtractor


class MovieLists:
    """Movie lists page operations - lists containing this movie."""

    def __init__(self, slug: str):
        """Initialize MovieLists with a movie slug."""
        self.slug = slug
        self.url = f"{DOMAIN}/film/{slug}/lists/"

    def get_lists(self) -> ListsCollection:
        return ListsExtractor.from_url(self.url)
