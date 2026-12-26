from letterboxdpy.constants.project import DOMAIN, VALID_RATINGS
from letterboxdpy.core.scraper import parse_url
from letterboxdpy.types import MovieReviewsByRatingResponse, MovieReviewsResponse
from letterboxdpy.utils.utils_url import get_page_url


class MovieReviews:
    """Movie reviews page operations - reviews for this movie."""

    def __init__(self, slug: str):
        self.slug = slug
        self.url = f"{DOMAIN}/film/{slug}/reviews/"

    def get_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsResponse:
        """Get recent reviews for this movie (defaults to 1 page)."""
        return extract_movie_reviews(self.url, page=page, max_pages=max_pages)

    def get_recent_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsResponse:
        """Get recent reviews for this movie (defaults to 1 page)."""
        return extract_movie_reviews(self.url, page=page, max_pages=max_pages)

    def get_all_popular_reviews(
        self, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsResponse:
        """Get popular reviews for this movie (defaults to 1 page)."""
        url = f"{self.url}by/activity/"
        return extract_movie_reviews(url, page=page, max_pages=max_pages)

    def get_reviews_by_rating(
        self, rating: float, page: int | None = None, max_pages: int | None = 1
    ) -> MovieReviewsByRatingResponse:
        """Get reviews filtered by rating (defaults to 1 page)."""
        return extract_movie_reviews_by_rating(
            self.url, rating, page=page, max_pages=max_pages
        )


def extract_movie_reviews(
    url: str, page: int | None = None, max_pages: int | None = 1
) -> MovieReviewsResponse:
    """Extract reviews for a movie with optional pagination limits."""
    if page is not None and page < 1:
        raise ValueError("Page number must be >= 1")
    if max_pages is not None and max_pages < 1:
        raise ValueError("max_pages must be >= 1")

    current_page = page or 1
    data: MovieReviewsResponse = {
        "available": False,
        "count": 0,
        "last_page": current_page,
        "reviews": {},
    }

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
            if not isinstance(full_text_url, str) or "viewing:" not in full_text_url:
                continue

            log_id = full_text_url.rstrip("/").split("viewing:")[-1]

            user = log.find("a", {"class": ["avatar"]})
            href = user.get("href") if user else None
            user_href = href if isinstance(href, str) else None
            user_link = DOMAIN + user_href if user_href else None
            username = user_href.strip("/") if user_href else None

            display_name_elem = log.find("strong", {"class": ["displayname"]})
            display_name = display_name_elem.text.strip() if display_name_elem else None

            rating_elem = log.find("span", {"class": ["inline-rating"]})
            rating: float | None = None
            if rating_elem:
                title = rating_elem.find("title")
                rating = (
                    float(title.text.count("★") + title.text.count("½") * 0.5)
                    if title
                    else None
                )

            review = "\n\n".join(
                p.get_text(" ", strip=True) for p in review_body.find_all("p")
            ).strip()
            review = review or None
            body_classes = review_body.get("class")
            spoiler = (
                "contains-spoilers" in body_classes
                if isinstance(body_classes, list)
                else False
            )

            date_elem = log.find("time", {"class": ["timestamp"]})
            date_attr = date_elem.get("datetime") if date_elem else None
            date = date_attr if isinstance(date_attr, str) else None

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


def extract_movie_reviews_by_rating(
    url: str, rating: float, page: int | None = None, max_pages: int | None = 1
) -> MovieReviewsByRatingResponse:
    """Extract reviews filtered by rating for a movie."""
    if rating not in VALID_RATINGS:
        raise ValueError(f"Invalid rating: {rating}. Must be one of {VALID_RATINGS}")

    rating_slug = str(int(rating)) if float(rating).is_integer() else str(rating)
    rated_url = f"{url.rstrip('/')}/rated/{rating_slug}/by/added/"
    extracted = extract_movie_reviews(rated_url, page=page, max_pages=max_pages)
    reviews = list(extracted["reviews"].values())
    return {
        "available": len(reviews) > 0,
        "count": len(reviews),
        "rating": rating,
        "reviews": reviews,
    }
