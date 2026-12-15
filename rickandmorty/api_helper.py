"""API communication only: sends requests and returns model objects."""
import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import Settings
from .models import Character, Episode

logger = logging.getLogger(__name__)


class ApiError(Exception):
    """Raised when a request to the API fails or the response is not as expected."""


class RickAndMortyClientAPI:
    def __init__(self, settings=None):
        self.settings = settings or Settings()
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
        """Send a GET request and return the JSON as a dict."""
        logger.debug(f"GET {url} params={params}")
        try:
            response = self.session.get(url, params=params, timeout=self.settings.timeout)
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as error:
            raise ApiError(f"Request to {url} failed: {error}") from error

    def get_all_episodes(self):
        """Return a list of Episode objects (goes over all the pages)."""
        episodes = []
        url = self.settings.base_url + self.settings.episodes_path
        while url:
            data = self._get(url)
            try:
                for item in data["results"]:
                    episodes.append(Episode.from_dict(item))
                url = data["info"]["next"]  # None on the last page
            except (KeyError, TypeError) as error:
                raise ApiError(f"Unexpected response from {url}: missing {error}") from error
        logger.info(f"Retrieved {len(episodes)} episodes")
        return episodes

    def get_character(self, url):
        """Return one Character object, given its URL."""
        data = self._get(url)
        try:
            return Character.from_dict(data)
        except (KeyError, TypeError) as error:
            raise ApiError(f"Character from {url} is missing field {error}") from error
