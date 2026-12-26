from typing import Any

from fastfingertips.string_utils import extract_number_from_text

from letterboxdpy.constants.project import DOMAIN
from letterboxdpy.core.scraper import parse_url
from letterboxdpy.types import UserTagItem
from letterboxdpy.utils.utils_url import extract_path_segment


class UserTags:
    def __init__(self, username: str) -> None:
        self.username = username
        self.url = f"{DOMAIN}/{self.username}/tags/"
        self.films_url = f"{DOMAIN}/{self.username}/tags/films/"
        self.diary_url = f"{DOMAIN}/{self.username}/tags/diary/"
        self.reviews_url = f"{DOMAIN}/{self.username}/tags/reviews/"
        self.lists_url = f"{DOMAIN}/{self.username}/tags/lists/"

    def get_user_tags(self) -> dict[str, Any]:
        return extract_user_tags(self.url)


def extract_user_tags(url: str) -> dict[str, Any]:
    BASE_URL = url
    PAGES = ["films", "diary", "reviews", "lists"]

    def extract_tags(page: str) -> dict[str, UserTagItem]:
        """Extract tags from the page."""

        def fetch_dom() -> Any:
            """Fetch and return the DOM for the page."""
            clean_base = BASE_URL.rstrip("/")
            return parse_url(f"{clean_base}/{page}/")

        def parse_tag(tag) -> UserTagItem:
            """Extract tag information from a single tag element."""
            name = tag.a.text.strip()
            title = tag.a["title"]
            link = tag.a["href"]
            slug = extract_path_segment(link, after="/tag/", before="/") or ""
            count = extract_number_from_text(tag.span.text) if tag.span else 1
            return {
                "name": name,
                "title": title,
                "slug": slug,
                "link": DOMAIN + link,
                "count": count or 1,
                "no": 0,
            }

        dom = fetch_dom()
        tags_ul = dom.find("ul", {"class": "tags-columns"})
        data: dict[str, UserTagItem] = {}

        if not tags_ul:
            return data

        tags = tags_ul.find_all("li")
        index = 1
        for tag in tags:
            if "href" in tag.a.attrs:
                tag_info = parse_tag(tag)
                tag_info["no"] = index
                if tag_info["slug"] is not None:
                    data[tag_info["slug"]] = tag_info
                index += 1

        return data

    data: dict[str, Any] = {}
    for page in PAGES:
        tags = extract_tags(page)
        data[page] = {"tags": tags, "count": len(tags)}

    data["total_count"] = sum(data[page]["count"] for page in PAGES)

    return data
