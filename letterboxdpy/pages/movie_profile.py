import re

from fastfingertips.string_utils import extract_number_from_text
from fastfingertips.url_utils import extract_path_segment

from letterboxdpy.constants.project import DOMAIN
from letterboxdpy.core.exceptions import (
    MovieNotFoundError,
)
from letterboxdpy.core.scraper import parse_url
from letterboxdpy.types import (
    CastMember,
    CrewMember,
    MovieDetailItem,
    MovieExtendedDetails,
    MovieGenreItem,
    MovieTrailer,
    PopularReview,
)
from letterboxdpy.utils.utils_parser import extract_json_ld_script, get_meta_content


class MovieProfile:
    """Movie profile page operations - main movie details."""

    def __init__(
        self,
        slug: str | None = None,
        *,
        tmdb: str | int | None = None,
        imdb: str | None = None,
    ):
        """Initialize MovieProfile with a movie slug or external ID."""
        # 1. Build URL
        if not slug:
            if tmdb:
                slug = f"tmdb/{tmdb}"
            elif imdb:
                slug = f"imdb/{imdb}"

        if slug and not str(slug).startswith("http"):
            # ID routes (tmdb/imdb) are top-level on Letterboxd
            # Standard slugs are under /film/
            prefix = "" if slug.startswith(("tmdb/", "imdb/")) else "film/"
            self.url = f"{DOMAIN}/{prefix}{slug}/"
        else:
            assert slug, "Provide slug, tmdb, or imdb to build Movie URL."
            self.url = slug

        # 2. Fetch and Validate
        self.dom = parse_url(self.url)

        if get_meta_content(self.dom, property="og:type") != "video.movie":
            raise MovieNotFoundError(str(slug), self.url)

        # 3. State Synchronization
        self.url: str = getattr(self.dom, "final_url", self.url)
        # Extract canonical slug if redirection happened, otherwise use identifier
        self.slug: str = extract_path_segment(self.url, after="/film/") or str(slug)
        self.script = extract_json_ld_script(self.dom)

    # one line contents
    def get_id(self) -> str:
        return extract_movie_id(self.dom)

    def get_title(self) -> str | None:
        return extract_movie_title(self.dom)

    def get_original_title(self) -> str | None:
        return extract_movie_original_title(self.dom)

    def get_runtime(self) -> int | None:
        return extract_movie_runtime(self.dom)

    def get_rating(self) -> float | None:
        return extract_movie_rating(self.dom, self.script)

    def get_year(self) -> int | None:
        return extract_movie_year(self.dom, self.script)

    def get_tmdb_link(self) -> str | None:
        return extract_movie_tmdb_link(self.dom)

    def get_tmdb_id(self) -> str | None:
        return extract_movie_tmdb_id(self.dom)

    def get_imdb_link(self) -> str | None:
        return extract_movie_imdb_link(self.dom)

    def get_imdb_id(self) -> str | None:
        return extract_movie_imdb_id(self.dom)

    def get_poster(self) -> str | None:
        return extract_movie_poster(self.script)

    def get_banner(self) -> str | None:
        return extract_movie_banner(self.dom)

    def get_tagline(self) -> str | None:
        return extract_movie_tagline(self.dom)

    # long contents
    def get_description(self) -> str | None:
        return extract_movie_description(self.dom)

    def get_trailer(self) -> MovieTrailer | None:
        return extract_movie_trailer(self.dom)

    def get_alternative_titles(self) -> list[str] | None:
        return extract_movie_alternative_titles(self.dom)

    def get_details(self) -> list[MovieDetailItem]:
        return extract_movie_details(self.dom)

    def get_extended_details(self) -> MovieExtendedDetails:
        """Get extended details (country, studio, language) from details page."""
        return extract_movie_extended_details(self.dom)

    def get_genres(self) -> list[MovieGenreItem]:
        return extract_movie_genres(self.dom, self.slug)

    def get_cast(self) -> list[CastMember]:
        return extract_movie_cast(self.dom)

    def get_crew(self) -> dict[str, list[CrewMember]]:
        return extract_movie_crew(self.dom)

    def get_popular_reviews(self) -> list[PopularReview]:
        return extract_movie_popular_reviews(self.dom)


# ONE LINE CONTENTS


def extract_movie_id(dom):
    """Extract movie ID from DOM."""
    elem = dom.find("span", "block-flag-wrapper")
    elem = elem.find("a")
    # join=True: extracts and joins all digits (e.g. data-report-url)
    return extract_number_from_text(elem.get("data-report-url"), join=True)


def extract_movie_title(dom):
    """Extract movie title from DOM."""
    h1_elem = dom.find("h1", {"class": ["primaryname"]})
    if h1_elem:
        span_elem = h1_elem.find("span", {"class": ["name"]})
        return span_elem.text if span_elem else h1_elem.text
    else:
        elem = dom.find("h1", {"class": ["filmtitle"]})
        return elem.text if elem else None


def extract_movie_original_title(dom):
    """Extract movie original title from DOM."""
    elem = dom.find("h2", {"class": ["originalname"]})
    return elem.text.strip() if elem else None


def extract_movie_runtime(dom):
    """Extract movie runtime from DOM."""
    elem = dom.find("p", {"class": ["text-footer"]})
    # join=True: extracts and joins all digits (e.g. '124 mins' -> 124)
    return extract_number_from_text(elem.text, join=True) if elem else None


def extract_movie_rating(dom, script=None):
    """Extract movie rating from DOM."""
    elem = dom.find("span", attrs={"class": "average-rating"})
    rating = elem.text if elem else None
    try:
        rating = (
            rating
            if rating
            else (script["aggregateRating"]["ratingValue"] if script else None)
        )
        return float(rating) if rating else None
    except (KeyError, ValueError):
        return None


def extract_movie_year(dom, script=None):
    """Extract movie year from DOM."""
    elem = dom.find("span", {"class": "releasedate"})
    year = elem.text if elem else None
    try:
        year = (
            year
            if year
            else (script["releasedEvent"][0]["startDate"] if script else None)
        )
        return int(year) if year else None
    except (KeyError, ValueError):
        return None


def extract_movie_tmdb_link(dom):
    """Extract TMDB link from DOM."""
    a = dom.find("a", {"data-track-action": ["TMDB"]})
    return a["href"] if a else None


def extract_movie_tmdb_id(dom):
    """Extract TMDB ID from DOM."""
    link = extract_movie_tmdb_link(dom)
    if link:
        # TMDB link usually contains movie/ID
        match = re.search(r"movie/(\d+)", link)
        return match.group(1) if match else None
    return None


def extract_movie_imdb_link(dom):
    """Extract IMDB link from DOM."""
    a = dom.find("a", {"data-track-action": ["IMDb"]})
    return a["href"] if a else None


def extract_movie_imdb_id(dom):
    """Extract IMDB ID from DOM."""
    link = extract_movie_imdb_link(dom)
    if link:
        match = re.search(r"tt\d+", link)
        return match.group(0) if match else None
    return None


def extract_movie_poster(script):
    """Extract movie poster from script."""
    # crop: list=(1500, 1000)
    # .replace('230-0-345', f'{crop[0]}-0-{crop[1]}')
    if script:
        poster = script.get("image", None)
        return poster.split("?")[0] if poster else None
    else:
        return None


def extract_movie_banner(dom):
    """Extract movie banner from DOM."""
    elem = dom.find("div", {"id": ["backdrop"]})
    if not elem:
        return None

    # Try high-res first, fallback to standard
    if "data-backdrop2x" in elem.attrs:
        return elem["data-backdrop2x"].split("?")[0]
    elif "data-backdrop" in elem.attrs:
        return elem["data-backdrop"].split("?")[0]

    return None


def extract_movie_tagline(dom):
    """Extract movie tagline from DOM."""
    elem = dom.find(attrs={"class": "tagline"})
    return elem.text if elem else None


# LONG CONTENTS


def extract_movie_description(dom):
    """Extract movie description from DOM."""
    # elem_section = page.find("div", attrs={'class': 'truncate'}).text
    return get_meta_content(dom, name="description")


def extract_movie_trailer(dom):
    """Extract movie trailer from DOM."""
    elem = dom.find("p", {"class": ["trailer-link"]})

    if elem:
        elem = elem.a["href"].lstrip("/").split("?")[0]
        trailer_id = elem.split("/")[-1]

        return {
            "id": trailer_id,
            "link": f"https://www.youtube.com/watch?v={trailer_id}",
            "embed_url": f"https://{elem}",
        }
    return None


def extract_movie_alternative_titles(dom):
    """Extract movie alternative titles from DOM."""
    data = dom.find(attrs={"class": "text-indentedlist"})
    text = data.text if data else None
    return [i.strip() for i in text.split(", ")] if text else None


def extract_movie_details(dom):
    """Extract movie details from DOM."""
    data = dom.find("div", {"id": ["tab-panel-details"]})
    data = data.find_all("a") if data else []

    details = []
    for item in data:
        url_parts = item["href"].split("/")

        _ = url_parts[1] == "films"
        item_type, slug = url_parts[1 + _ : 3 + _]

        details.append(
            {
                "type": item_type,
                "name": item.text.strip(),
                "slug": slug,
                "url": DOMAIN + "/".join(url_parts),
            }
        )

    return details


def extract_movie_extended_details(dom) -> MovieExtendedDetails:
    """Extract detailed movie information from details page."""
    dom_details = dom.find("div", {"id": ["tab-panel-details"]})

    data: MovieExtendedDetails = {"country": [], "studio": [], "language": []}

    if dom_details:
        for a in dom_details.find_all("a"):
            href = a.get("href", "")
            text = a.text.strip()
            if isinstance(href, str):
                if href.startswith("/studio/"):
                    data["studio"].append(text)
                elif href.startswith("/films/country/"):
                    data["country"].append(text)
                elif href.startswith("/films/language/"):
                    data["language"].append(text)

    return data


def extract_movie_genres(dom, slug):
    """Extract movie genres from DOM."""
    data = dom.find("div", {"id": ["tab-panel-genres"]})
    data = data.find_all("a") if data else []

    genres = []
    for item in data:
        url_parts = item["href"].split("/")

        genres.append(
            {
                "type": url_parts[2],
                "name": item.text,
                "slug": url_parts[3],
                "url": DOMAIN + "/".join(url_parts),
            }
        )

    if genres and slug == genres[-1]["type"]:
        genres.pop()  # for show all button

    return genres


def extract_movie_cast(dom):
    """Extract movie cast from DOM."""
    data = dom.find("div", {"id": ["tab-panel-cast"]})
    data = data.find_all("a", {"class": {"tooltip"}}) if data else []

    cast = []
    for person in data:
        name = person.text
        role_name = person["title"] if "title" in person.attrs else None
        url = person["href"]
        slug = url.split("/")[-2]

        cast.append(
            {"name": name, "role_name": role_name, "slug": slug, "url": DOMAIN + url}
        )

    return cast


def extract_movie_crew(dom):
    """Extract movie crew from DOM."""
    data = dom.find("div", {"id": ["tab-panel-crew"]})
    data = data.find_all("a") if data else []

    crew = {}
    for person in data:
        name = person.text
        url = person["href"]

        job, slug = filter(None, url.split("/"))
        job = job.replace("-", "_")

        if job not in crew:
            crew[job] = []

        crew[job].append({"name": name, "slug": slug, "url": DOMAIN + url})

    return crew


def extract_movie_popular_reviews(dom) -> list[PopularReview]:
    """Extract popular reviews from main movie page."""
    container_section = dom.find("section", {"class": ["film-reviews"]})

    def get_text_or_none(element) -> str | None:
        return element.text.strip() if (element and element.text) else None

    def extract_reviewer_username(article) -> str | None:
        return article.get("data-person")

    def extract_reviewer_display_name(article) -> str | None:
        return get_text_or_none(article.find("strong", {"class": ["displayname"]}))

    def extract_review_link(article) -> str | None:
        context_link = article.find("a", {"class": ["context"]})
        href = context_link.get("href") if context_link else None
        return (DOMAIN + href) if href else None

    def extract_rating(article) -> float | None:
        """Extracts the rating element from a review and converts it to a numerical value 0-5 (float)."""

        rating_svg = article.select_one("svg.glyph.-rating")

        # [LEGACY NOTE]: Original robust finding logic (kept as reference)
        # rating_span = article.find("span", {"class": ["rating"]})
        # if not (rating_span and rating_span.text):
        #     for span in article.find_all("span"):
        #         classes = span.get("class") or []
        #         if any((cls == "rating") or cls.startswith("rating") for cls in classes):
        #             rating_span = span
        #             break

        if rating_svg is not None:
            rating_label = rating_svg.get("aria-label")
            if rating_label:
                return rating_label.count("★") + rating_label.count("½") * 0.5

        return None

    def extract_review_text(article) -> str | None:
        body_div = article.find("div", {"class": ["body-text"]})
        paragraph = body_div.find("p") if body_div else None
        return get_text_or_none(paragraph)

    def extract_review_likes(article) -> int | None:
        paragraph = article.find(
            "p", {"class": ["like-link-target", "react-component"]}
        )
        if paragraph:
            likes = paragraph.get("data-count")
            return int(likes) if likes and likes.isdigit() else None
        return None

    reviews: list[PopularReview] = []
    if container_section:
        article_elements = container_section.find_all(
            "article", {"class": ["production-viewing"]}
        )
        for article in article_elements:
            reviews.append(
                {
                    "user": {
                        "username": extract_reviewer_username(article),
                        "display_name": extract_reviewer_display_name(article),
                    },
                    "likes": extract_review_likes(article),
                    "link": extract_review_link(article),
                    "rating": extract_rating(article),
                    "review": extract_review_text(article),
                }
            )

    return reviews
