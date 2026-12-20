"""Tests for the List class."""

import unittest
from unittest.mock import patch

import pytest
from bs4 import BeautifulSoup

from letterboxdpy.list import List
from letterboxdpy.pages.user_list import extract_movies


@pytest.mark.smoke()
class TestList(unittest.TestCase):
    """Integration tests for List scraping methods."""

    @classmethod
    def setUpClass(cls):
        cls.list_instance = List("official", "letterboxds-top-500-films")

    def test_list_url_format(self):
        """Test list URL ends with a trailing slash to prevent 403 Forbidden errors."""
        self.assertTrue(self.list_instance.url.endswith("/"))
        self.assertEqual(
            self.list_instance.url,
            "https://letterboxd.com/official/list/letterboxds-top-500-films/",
        )

    def test_list_metadata(self):
        """Test basic metadata extraction of a list."""
        self.assertTrue(bool(self.list_instance.title))
        self.assertEqual(self.list_instance.username, "official")
        self.assertTrue(bool(self.list_instance.author))
        self.assertGreater(self.list_instance.count, 0)

    def test_list_movies(self):
        """Test movie extraction from a list."""
        movies = self.list_instance.movies
        self.assertIsInstance(movies, dict)
        self.assertGreater(len(movies), 0)

    def test_list_pagination_constants(self):
        """Test pagination constant for UserList."""
        from letterboxdpy.pages.user_list import UserList

        self.assertEqual(UserList.FILMS_PER_PAGE, 100)


class TestExtractMoviesPagination(unittest.TestCase):
    """Offline unit tests for extract_movies pagination logic."""

    @staticmethod
    def _build_page_dom(film_ids: list[str], has_next: bool) -> BeautifulSoup:
        posters = "".join(
            f'<li class="posteritem">'
            f'<div class="react-component" data-film-id="{fid}" '
            f'data-item-slug="film-{fid}" data-item-name="Film {fid} (2020)"></div>'
            f"</li>"
            for fid in film_ids
        )
        next_link = '<a class="next" href="/page/next/">Older</a>' if has_next else ""
        return BeautifulSoup(f"<ul>{posters}</ul><div>{next_link}</div>", "lxml")

    def test_continues_past_page_with_duplicate_film(self):
        """Paging must follow a.next even if deduped count < items_per_page."""
        page1 = self._build_page_dom(["1", "1", "2"], has_next=True)
        page2 = self._build_page_dom(["3", "4"], has_next=False)

        with patch(
            "letterboxdpy.pages.user_list.parse_url", side_effect=[page1, page2]
        ):
            movies = extract_movies(
                "https://letterboxd.com/user/list/test/",
                items_per_page=3,
            )

        self.assertEqual(set(movies.keys()), {"1", "2", "3", "4"})

    def test_stops_without_extra_request_when_no_next_link(self):
        """Paging must stop when a.next is missing, even if page is full."""
        page1 = self._build_page_dom(["1", "2"], has_next=False)

        with patch(
            "letterboxdpy.pages.user_list.parse_url", return_value=page1
        ) as mock_parse:
            movies = extract_movies(
                "https://letterboxd.com/user/list/test/",
                items_per_page=2,
            )

        self.assertEqual(set(movies.keys()), {"1", "2"})
        self.assertEqual(mock_parse.call_count, 1)


if __name__ == "__main__":
    unittest.main()
