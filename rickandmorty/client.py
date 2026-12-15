"""Simple client for https://rickandmortyapi.com/."""
import logging
import random
import requests

from .models import Character

logger = logging.getLogger(__name__)

BASE_URL = "https://rickandmortyapi.com/api"
TIMEOUT = 10


class ApiError(Exception):
    """Raised when a request to the API fails."""


class RickAndMortyClient:
    def __init__(self, base_url=BASE_URL, timeout=TIMEOUT):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()

    def _get(self, url, params=None):
        """Send a GET request and return the JSON as a dict."""
        logger.debug(f"GET {url} params={params}")
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as error:
            raise ApiError(f"Request to {url} failed: {error}")

    def get_all_episodes(self):
        """Return a list of all episodes (goes over all the pages)."""
        episodes = []
        url = self.base_url + "/episode"
        while url:
            data = self._get(url)
            episodes.extend(data["results"])
            url = data["info"]["next"]  # None on the last page
        logger.info(f"Retrieved {len(episodes)} episodes")
        return episodes

    def get_random_episode(self, min_characters=30):
        """Return a random episode that has at least min_characters characters."""
        candidates = []
        for episode in self.get_all_episodes():
            if len(episode["characters"]) >= min_characters:
                candidates.append(episode)
        if not candidates:
            raise LookupError(f"No episode has at least {min_characters} characters")
        episode = random.choice(candidates)
        logger.info(f"Selected {episode['episode']} from {len(candidates)} candidates")
        return episode

    def get_character(self, url):
        """Return one Character object, given its URL."""
        data = self._get(url)
        try:
            return Character.from_dict(data)
        except KeyError as error:
            raise ApiError(f"Character from {url} is missing field {error}")

    def get_distinct_characters(self, episode, count=2):
        """Return count different characters of the episode, chosen randomly."""
        urls = episode["characters"][:]  # copy, so the episode is not changed
        if len(urls) < count:
            raise LookupError(f"Episode {episode['episode']} has fewer than {count} characters")
        random.shuffle(urls)
        characters = []
        for url in urls[:count]:
            characters.append(self.get_character(url))
        return characters

    def save_introductions(self, characters, filename):
        """Write the introduction of each character to a text file, one per line."""
        with open(filename, "w", encoding="utf-8") as file:
            for character in characters:
                file.write(character.introduction() + "\n")

    def compare_locations(self, character1, character2):
        """Return a message saying whether the two characters share the same location."""
        if character1.location == "unknown" or character2.location == "unknown":
            return f"Cannot compare: the location of {character1.name} or {character2.name} is unknown."
        if character1.location == character2.location:
            return f"{character1.name} and {character2.name} share the same location: {character1.location}."
        return (
            f"{character1.name} ({character1.location}) and "
            f"{character2.name} ({character2.location}) are in different locations."
        )
