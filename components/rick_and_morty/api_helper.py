"""API communication only: sends requests and returns model objects."""
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import MainSettings
from .logger import logger
from .models import Character, Episode


NOT_FOUND_MESSAGE = "404 Client Error: Not Found for url"

# Same shape as the API response, with empty values.
EMPTY_CHARACTER_DATA = {
    "id": None,
    "name": "",
    "status": "",
    "species": "",
    "location": {"name": ""},
    "image": "",
}


def _preview(text, limit=500):
    """Shorten a long response body for the log."""
    return text if len(text) <= limit else f"{text[:limit]}... ({len(text) - limit} more characters)"


class ApiError(Exception):
    """Raised when a request to the API fails or the response is not as expected."""

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code  # HTTP status code, when there was a response


class RickAndMortyClientAPI:
    def __init__(self, settings=None):
        self.settings = settings or MainSettings()
        self.session = requests.Session()  # one session = connection is reused

        retry = Retry(
            total=self.settings.retries,
            backoff_factor=self.settings.backoff_factor,
            status_forcelist=self.settings.retry_status_codes,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _get(self, url, params=None):
        """Send a GET request and return (json dict, HTTP status code)."""
        logger.info(f"GET {url} params={params}")
        started = time.perf_counter()
        try:
            response = self.session.get(url, params=params, timeout=self.settings.timeout)
            elapsed = time.perf_counter() - started
            logger.info(f"<- {response.status_code} {response.reason} in {elapsed * 1000:.0f}ms, "
                        f"{len(response.content)} bytes, {response.headers.get('Content-Type', '?')}")
            response.raise_for_status()
            data = response.json()
            logger.debug(f"response body: {_preview(response.text)}")
            return data, response.status_code
        except (requests.RequestException, ValueError) as error:
            elapsed = time.perf_counter() - started
            status_code = getattr(getattr(error, "response", None), "status_code", None)
            logger.error(f"GET {url} failed after {elapsed * 1000:.0f}ms "
                         f"({type(error).__name__}, status={status_code}): {error}")
            raise ApiError(f"Request to {url} failed: {error}", status_code) from error

    def get_all_episodes(self):
        """Return a list of Episode objects (goes over all the pages)."""
        episodes = []
        url = self.settings.api_url + self.settings.episodes_path
        while url:
            data, _ = self._get(url)
            try:
                for item in data["results"]:
                    episodes.append(Episode.from_dict(item))
                url = data["info"]["next"]  # None on the last page
            except (KeyError, TypeError) as error:
                raise ApiError(f"Unexpected response from {url}: missing {error}") from error
        logger.info(f"Retrieved {len(episodes)} episodes")
        return episodes

    def get_characters_count(self):
        """Return the number of characters in the API (character ids run from 1 to this number)."""
        url = self.settings.api_url + self.settings.characters_path
        data, _ = self._get(url)
        try:
            return data["info"]["count"]
        except (KeyError, TypeError) as error:
            raise ApiError(f"Unexpected response from {url}: missing {error}") from error

    def get_character(self, url):
        """Return (Character, status_code), given the character URL.

        If the API answers 404 (character not found), an empty Character and the
        status code are returned instead of raising.
        """
        try:
            data, status_code = self._get(url)
            return Character.from_dict(data), status_code
        except (KeyError, TypeError) as error:
            raise ApiError(f"Character from {url} is missing field {error}") from error
        except ApiError as error:
            if NOT_FOUND_MESSAGE in str(error):
                logger.warning(f"Character not found: {url}")
                return Character.from_dict(EMPTY_CHARACTER_DATA), error.status_code
            raise
