from letterboxdpy.constants.project import DOMAIN
from letterboxdpy.core.scraper import parse_url
from letterboxdpy.utils.utils_url import get_page_url


class MovieReviews:
    """Movie reviews page operations - reviews for this movie."""

    def __init__(self, slug: str):
        self.slug = slug
        self.url = f"{DOMAIN}/film/{slug}/reviews/"

    def get_reviews(self, page: int | None = None, max_pages: int | None = 1) -> dict:
        """Get recent reviews for this movie (defaults to 1 page)."""
        return extract_movie_reviews(self.url, page=page, max_pages=max_pages)

    def get_recent_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> dict:
        """Get recent reviews for this movie (defaults to 1 page)."""
        return extract_movie_reviews(self.url, page=page, max_pages=max_pages)

    def get_all_popular_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> dict:
        """Get popular reviews for this movie (defaults to 1 page)."""
        url = f"{self.url}by/activity/"
        return extract_movie_reviews(url, page=page, max_pages=max_pages)

    def get_reviews_by_rating(self, rating: float) -> dict:
        """Get reviews filtered by rating."""
        return extract_movie_reviews_by_rating(self.url, rating)


def extract_movie_reviews(
    url: str, page: int | None = None, max_pages: int | None = 1
) -> dict:
    """Extract reviews for a movie with optional pagination limits."""
    if page is not None and page < 1:
        raise ValueError("Page number must be >= 1")
    if max_pages is not None and max_pages < 1:
        raise ValueError("max_pages must be >= 1")

    current_page = page or 1
    data = {"available": False, "count": 0, "last_page": current_page, "reviews": {}}

    while True:
        dom = parse_url(get_page_url(url, current_page))

        logs = dom.find_all("article", {"class": ["production-viewing"]})

        if not logs:
            break

        for log in logs:
            review_body = log.find("div", {"class": ["js-review-body"]})

            if not review_body:
                continue

            full_text_url = review_body.get("data-full-text-url")
            if not full_text_url or "viewing:" not in full_text_url:
                continue

            log_id = full_text_url.rstrip("/").split("viewing:")[-1]

            user = log.find("a", {"class": ["avatar"]})
            user_link = DOMAIN + user["href"] if user and user.get("href") else None
            username = user["href"].strip("/") if user and user.get("href") else None

            display_name = log.find("strong", {"class": ["displayname"]})
            display_name = display_name.text.strip() if display_name else None

            rating = log.find("span", {"class": ["inline-rating"]})
            if rating:
                title = rating.find("title")
                rating = (
                    title.text.count("★") + title.text.count("½") * 0.5
                    if title
                    else None
                )

            review = "\n\n".join(
                p.get_text(" ", strip=True) for p in review_body.find_all("p")
            ).strip()
            review = review or None
            spoiler = "contains-spoilers" in review_body.get("class", [])

            date = log.find("time", {"class": ["timestamp"]})
            date = date["datetime"] if date and date.get("datetime") else None

            data["reviews"][log_id] = {
                "user": {
                    "username": username,
                    "display_name": display_name,
                    "link": user_link,
                },
                "rating": rating,
                "review": {"content": review, "spoiler": spoiler},
                "date": date,
            }

        data["last_page"] = current_page

        if (
            page is not None
            or dom.select_one("a.next") is None
            or (max_pages is not None and current_page >= max_pages)
        ):
            break

        current_page += 1

    data["count"] = len(data["reviews"])
    data["available"] = data["count"] > 0
    return data


def extract_movie_reviews_by_rating(url: str, rating: float) -> dict:
    """Extract reviews filtered by rating for a movie."""
    return {"available": False, "count": 0, "rating": rating, "reviews": []}
