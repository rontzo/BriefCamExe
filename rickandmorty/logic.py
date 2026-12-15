"""Business logic. Works on model objects; the only API call goes through the client."""
import logging
import random

logger = logging.getLogger(__name__)


def get_random_episode(episodes, min_characters=30):
    """Return a random episode that has at least min_characters characters."""
    candidates = []
    for episode in episodes:
        if len(episode.character_urls) >= min_characters:
            candidates.append(episode)
    if not candidates:
        raise LookupError(f"No episode has at least {min_characters} characters")
    episode = random.choice(candidates)
    logger.info(f"Selected {episode.code} from {len(candidates)} candidates")
    return episode


def get_distinct_characters(client, episode, count=2):
    """Return count different characters of the episode, chosen randomly."""
    urls = episode.character_urls[:]  # copy, so the episode is not changed
    if len(urls) < count:
        raise LookupError(f"Episode {episode.code} has fewer than {count} characters")
    random.shuffle(urls)
    characters = []
    for url in urls[:count]:
        character, _ = client.get_character(url)
        characters.append(character)
    logger.info(f"Selected characters: {[character.name for character in characters]}")
    return characters


def save_introductions(characters, filename):
    """Write the introduction of each character to a text file, one per line."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for character in characters:
                file.write(character.introduction() + "\n")
    except OSError as error:
        logger.error(f"Could not write {filename}: {error}")
        raise
    logger.info(f"Saved {len(characters)} introductions to {filename}")


def compare_locations(character1, character2):
    """Return a message saying whether the two characters share the same location."""
    if character1.location == "unknown" or character2.location == "unknown":
        return f"Cannot compare: the location of {character1.name} or {character2.name} is unknown."
    if character1.location == character2.location:
        return f"{character1.name} and {character2.name} share the same location: {character1.location}."
    return (
        f"{character1.name} ({character1.location}) and "
        f"{character2.name} ({character2.location}) are in different locations."
    )
