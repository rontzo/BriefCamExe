"""Minimal client for https://rickandmortyapi.com/."""
import logging
import random

import requests

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://rickandmortyapi.com/api"
DEFAULT_TIMEOUT = 10


class ApiError(Exception):
    """Raised when a request to the API fails or returns an unexpected response."""


class RickAndMortyClient:
    def __init__(self, base_url: str = DEFAULT_BASE_URL, timeout: float = DEFAULT_TIMEOUT):
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = requests.Session()  # reuses the connection between calls

    def _get(self, url: str, params: dict | None = None) -> dict:
        logger.debug("GET %s params=%s", url, params)
        try:
            response = self._session.get(url, params=params, timeout=self._timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise ApiError(f"Request to {url} failed: {exc}") from exc
        except ValueError as exc:  # invalid JSON
            raise ApiError(f"Invalid JSON received from {url}") from exc

    def get_episodes_page(self, page: int = 1) -> dict:
        """Return one raw page: {"info": {...}, "results": [...]}."""
        return self._get(f"{self._base_url}/episode", params={"page": page})

    def get_all_episodes(self) -> list[dict]:
        """Return every episode, following pagination until there is no next page."""
        episodes: list[dict] = []
        data = self.get_episodes_page()
        while True:
            try:
                episodes.extend(data["results"])
                next_url = data["info"]["next"]
            except (KeyError, TypeError) as exc:
                raise ApiError(f"Unexpected response structure: {exc!r}") from exc
            if not next_url:
                break
            data = self._get(next_url)
        logger.info("Retrieved %d episodes", len(episodes))
        return episodes

    def get_random_episode(self, min_characters: int = 30) -> dict:
        """Return a random episode that has at least `min_characters` characters."""
        candidates = []
        for ep in self.get_all_episodes():
            if len(ep["characters"]) >= min_characters:
                candidates.append(ep)
        if not candidates:
            raise LookupError(f"No episode has at least {min_characters} characters")
        episode = random.choice(candidates)
        logger.info("Selected %s from %d candidates", episode["episode"], len(candidates))
        return episode
