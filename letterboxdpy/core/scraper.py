import random
import time
from typing import ClassVar
from urllib.parse import quote

from bs4 import BeautifulSoup, Tag
from curl_cffi import requests
from fastfingertips.terminal_utils import get_input

from letterboxdpy.constants.project import SITE
from letterboxdpy.core.exceptions import (
    AccessDeniedError,
    InvalidResponseError,
    PageLoadError,
    PrivateRouteError,
    ResourceNotFoundError,
)
from letterboxdpy.utils.utils_file import JsonFile
from letterboxdpy.utils.utils_url import normalize_letterboxd_url


class Scraper:
    """A class for scraping and parsing web pages."""

    # Error Detection Patterns
    BLOCK_KEYWORDS: ClassVar[list[str]] = [
        "cloudflare",
        "permission denied",
        "security challenge",
        "captcha",
        "verify you are human",
        "checking your browser",
        "access denied",
        "ddos protection",
    ]

    # Standard Error Messages
    ERR_VPN_BLOCK = "IP or VPN Blocked: Letterboxd is blocking this request. Try disabling your VPN/Proxy."
    ERR_FORBIDDEN_FALLBACK = (
        "Forbidden: Access denied. Your network might be restricted or IP is flagged."
    )
    ERR_PRIVATE_RESOURCE = "This resource is classified or private."
    ERR_UNKNOWN = "Unknown error occurred"

    _session = None
    # Root referer requires a trailing slash per RFC 9110 §4.2.3 URI normalization
    headers: ClassVar[dict[str, str]] = {
        "referer": SITE,
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "accept-encoding": "gzip, deflate, br",
        "accept-language": "en-US,en;q=0.9",
    }
    builder = "lxml"
    timeout = (10, 30)  # (connect, read) in seconds; set None to disable

    def __init__(self, domain: str = headers["referer"], user_agent: str | None = None):
        """Initialize the scraper with the specified domain and user-agent."""
        self.headers = self.headers.copy()  # ty: ignore[invalid-attribute-access]
        if domain:
            if not domain.startswith(("http://", "https://")):
                domain = f"https://{domain}"
            if not domain.endswith("/"):
                domain = f"{domain}/"
        self.headers["referer"] = domain
        if user_agent:
            self.headers["user-agent"] = user_agent

    @classmethod
    def instance(cls) -> requests.Session:
        """Returns a singleton session instance."""
        if cls._session is None:
            cls._session = requests.Session()
        return cls._session

    @classmethod
    def set_instance(cls, session: requests.Session) -> None:
        """Sets the singleton session instance."""
        cls._session = session

    @classmethod
    def get_page(cls, url: str) -> BeautifulSoup:
        """Fetch, check, and parse the HTML content from the specified URL."""
        response = cls._fetch(url)
        cls._check_for_errors(url, response)
        return cls._parse_html(response)

    @classmethod
    def _fetch(cls, url: str) -> requests.Response:
        """Fetch the HTML content from the specified URL using a session with robust retry logic."""
        url = normalize_letterboxd_url(url)
        max_retries = 5
        last_exception = None
        response = None

        for attempt in range(max_retries):
            try:
                session = cls.instance()
                # Progressive timeout: increase timeout on each attempt
                current_timeout: tuple[int, int] = (
                    cls.timeout[0] + attempt * 2,
                    cls.timeout[1] + attempt * 5,
                )

                response = session.get(
                    url,
                    headers=cls.headers,
                    timeout=current_timeout,
                    impersonate="chrome120",
                )

                # Success
                if response.status_code == 200:
                    return response

                # Cloudflare or temporary block (403)
                if response.status_code == 403 and attempt < max_retries - 1:
                    wait = 2 * (attempt + 1) + random.random()  # noqa: S311
                    time.sleep(wait)
                    continue

                # Other status codes (404, 500 etc.) handled in _check_for_errors after loop
                return response

            except requests.errors.RequestsError as e:
                last_exception = e
                if attempt < max_retries - 1:
                    # Network instability (like VPN switching) needs longer waits
                    # Attempt 0: ~3s, 1: ~6s, 2: ~9s... etc.
                    wait = 3 * (attempt + 1) + random.random()  # noqa: S311
                    time.sleep(wait)
                    continue
                break

        if last_exception:
            raise PageLoadError(
                url,
                f"Network error ({type(last_exception).__name__}): {last_exception!s}",
            )

        if response is not None:
            return response

        raise PageLoadError(url, "Failed to fetch page after multiple attempts")

    @classmethod
    def _check_for_errors(cls, url: str, response: requests.Response) -> None:
        """Check the response for errors and raise an exception if found."""
        if response.status_code != 200:
            error_message = cls._get_error_message(response)
            formatted_error_message = cls._format_error(url, response, error_message)

            if response.status_code == 404:
                raise ResourceNotFoundError(url)

            if response.status_code == 403:
                # Differentiate between VPN/IP blocks and private profiles
                is_blocked = (
                    error_message == cls.ERR_VPN_BLOCK
                    or error_message.startswith("Forbidden:")
                )

                if is_blocked:
                    raise AccessDeniedError(message=error_message, url=url)

                raise PrivateRouteError(url=url, message=error_message)

            raise InvalidResponseError(
                formatted_error_message, code=response.status_code
            )

    @classmethod
    def _get_error_message(cls, response: requests.Response) -> str:
        """Extract the error message from the response, if available."""
        # 1. DOM-based detection — check Letterboxd's own error message first.
        #    Private resources (watchlists, lists) return a full HTML page with
        #    <section class="message"><strong> even on 403, so this takes priority.
        dom = BeautifulSoup(response.text, cls.builder)
        message_section = dom.find("section", {"class": "message"})

        if isinstance(message_section, Tag):
            section_text = message_section.get_text().lower()
            if "falken" in section_text or "classified" in section_text:
                return cls.ERR_PRIVATE_RESOURCE

            strong = message_section.find("strong")
            if strong:
                strong_text = strong.get_text()
                if (
                    "falken" in strong_text.lower()
                    or "classified" in strong_text.lower()
                ):
                    return cls.ERR_PRIVATE_RESOURCE
                return strong_text

        # 2. Cloudflare challenge detection — cf-mitigated is only set on a real
        #    bot/IP block; app-level 403s leave it absent.
        is_cf_challenge = response.headers.get("cf-mitigated") == "challenge"
        if response.status_code == 403 and is_cf_challenge:
            return cls.ERR_VPN_BLOCK

        # 3. Text-based detection (fallback for edge cases without DOM message)
        if response.status_code == 403 and any(
            kw in response.text.lower() for kw in cls.BLOCK_KEYWORDS
        ):
            return cls.ERR_VPN_BLOCK

        if response.status_code == 403:
            return f"{cls.ERR_FORBIDDEN_FALLBACK} URL: {response.url}"

        return cls.ERR_UNKNOWN

    @classmethod
    def _format_error(cls, url: str, response: requests.Response, message: str) -> str:
        """Format the error message for logging or raising exceptions."""
        return JsonFile.stringify(
            {
                "code": response.status_code,
                "reason": str(response.reason),
                "url": url,
                "message": message,
            },
            indent=2,
        )

    @classmethod
    def _parse_html(cls, response: requests.Response) -> BeautifulSoup:
        """Parse the HTML content from the response."""
        try:
            soup = BeautifulSoup(response.text, cls.builder)
            # Attach the final URL after all redirections.
            # This allows downstream page classes (like MovieProfile) to resolve
            # the canonical slug from an external ID in a single network request.
            soup.final_url = response.url  # ty: ignore[missing-attribute]
            return soup
        except Exception as e:
            raise InvalidResponseError(f"Error parsing response: {e}") from e


def parse_url(url: str) -> BeautifulSoup:
    """Fetch and parse the HTML content from the specified URL using the Scraper class."""
    return Scraper.get_page(url)


def url_encode(query: str, safe: str = "") -> str:
    """URL encode the given query."""
    return quote(query, safe=safe)


if __name__ == "__main__":
    from fastfingertips.terminal_utils import setup_encoding

    setup_encoding()

    input_domain = ""
    while not len(input_domain.strip()):
        input_domain = get_input("Enter url: ", index=0)

    print(f"Parsing {input_domain}...")

    parsed_dom = parse_url(input_domain)

    title_text = "No Title"
    if parsed_dom.title and parsed_dom.title.string:
        title_text = parsed_dom.title.string

    print(f"Title: {title_text}")

    input("Click Enter to see the DOM...")
    print(f"HTML: {parsed_dom.prettify()}")
    print("*" * 20 + "\nDone!")
