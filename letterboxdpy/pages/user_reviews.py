from letterboxdpy.constants.project import DOMAIN
from letterboxdpy.core.scraper import parse_url
from letterboxdpy.types import UserReviewsResponse
from letterboxdpy.utils.movies_extractor import extract_movie_info
from letterboxdpy.utils.utils_parser import (
    parse_rating,
    parse_review_date,
    parse_review_text,
)
from letterboxdpy.utils.utils_url import get_page_url


class UserReviews:
    def __init__(self, username: str) -> None:
        self.username = username
        self.url = f"{DOMAIN}/{self.username}/films/reviews/"

    def get_reviews(
        self,
        page: int | None = None,
        max_pages: int | None = None,
    ) -> UserReviewsResponse:
        return extract_user_reviews(self.url, page=page, max_pages=max_pages)


def _validate_pagination(page: int | None, max_pages: int | None) -> None:
    """Validate optional pagination bounds."""
    if page is not None and page < 1:
        raise ValueError("page must be >= 1")
    if max_pages is not None and max_pages < 1:
        raise ValueError("max_pages must be >= 1")


def extract_user_reviews(
    url: str,
    page: int | None = None,
    max_pages: int | None = None,
) -> UserReviewsResponse:
    """
    Returns a dictionary containing user reviews. The keys are unique log IDs,
    and each value is a dictionary with details about the review,
    including movie information, review type, rating, review content, date (ISO string), etc.
    """
    _validate_pagination(page, max_pages)

    LOGS_PER_PAGE = 12

    current_page = page or 1
    data: UserReviewsResponse = {"reviews": {}}
    while True:
        dom = parse_url(get_page_url(url, current_page))

        container = dom.find("div", {"class": ["viewing-list"]})

        if not container:
            # No container (div.viewing-list) found in the page.
            # User has no reviews, or we've gone past the last page.
            break

        logs = container.find_all("article")

        if not logs:
            # No item (article) found in container.
            break

        for log in logs:
            # Extract movie info using centralized logic
            parent = log.parent
            if parent is None:
                continue
            container = parent.find("div", {"class": "react-component"}) or parent.div
            movie_data = extract_movie_info(container)

            if not movie_data:
                continue

            movie_id, m_info = movie_data
            movie_name = m_info["name"]
            slug = m_info["slug"]
            movie_link = m_info["url"]

            # Find release year in spans
            release = m_info.get("year")
            if not release:
                spans = log.find_all("span")
                for span in spans:
                    if (
                        span.text
                        and span.text.strip().isdigit()
                        and len(span.text.strip()) == 4
                    ):
                        release = int(span.text.strip())
                        break

            log_id = str(log["data-object-id"]).split(":")[-1]
            # str ^^^--- log_id: unique id of the review.
            if log.a is None:
                continue
            log_link = DOMAIN + str(log.a["href"])

            log_no = log_link.split(slug)[-1]
            log_no = int(log_no.replace("/", "")) if log_no.count("/") == 2 else 0
            # int ^^^--- log_no: there can be multiple reviews for a movie.
            #            counting starts from zero.
            #            example for first review:  /username/film/movie_name/
            #            example for first review:  /username/film/movie_name/0/
            #            example for second review: /username/film/movie_name/1/
            #                the number is specified at the end of the url ---^
            rating = parse_rating(log)
            # float ^^^--- rating: the numerical value of the rating given in the review (0.5-5.0)
            review, spoiler = parse_review_text(log)
            # str ^^^--- review: the text content of the review.
            #            spoiler warning is checked to include or exclude the first paragraph.
            date_elem = log.find(
                "span",
                {
                    "class": ["date"],
                },
            )
            if date_elem is None:
                continue
            prev_sibling = date_elem.find_previous_sibling()
            if prev_sibling is None:
                continue
            log_type = prev_sibling.text.strip()
            # str   ^^^--- log_type: Types of logs, such as:
            #              'Rewatched': (in diary) review, watched and rewatched
            #              'Watched':   (in diary) review and watched
            #              'Added': (not in diary) review
            date = parse_review_date(log_type, date_elem)
            # str ^^^--- date: the date of the review (ISO 8601 format).
            #             example: '2024-01-01T00:00:00.000000Z'

            data["reviews"][log_id] = {
                # static
                "movie": {
                    "name": movie_name,
                    "slug": slug,
                    "id": movie_id,
                    "release": release,
                    "link": movie_link,
                },
                # dynamic
                "type": log_type,
                "no": log_no,
                "link": log_link,
                "rating": rating,
                "review": {"content": review, "spoiler": spoiler},
                "date": date,
                "page": current_page,
            }

        if (
            page is not None
            or len(logs) < LOGS_PER_PAGE
            or (max_pages and current_page >= max_pages)
        ):
            break
        current_page += 1

    data["count"] = len(data["reviews"])
    data["last_page"] = current_page
    return data
