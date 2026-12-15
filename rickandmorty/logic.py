"""Business logic on top of the API client."""
import random


def get_distinct_characters(client, episode, count=2):
    """Return count different characters of the episode, chosen randomly."""
    urls = episode["characters"][:]  # copy, so the episode is not changed
    if len(urls) < count:
        raise LookupError(f"Episode {episode['episode']} has fewer than {count} characters")
    random.shuffle(urls)
    characters = []
    for url in urls[:count]:
        characters.append(client.get_character(url))
    return characters


def save_introductions(characters, filename):
    """Write the introduction of each character to a text file, one per line."""
    with open(filename, "w", encoding="utf-8") as file:
        for character in characters:
            file.write(character.introduction() + "\n")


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
