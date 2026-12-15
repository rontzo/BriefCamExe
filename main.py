import logging
import sys

from rickandmorty import ApiError, RickAndMortyClientAPI, Settings
from rickandmorty.logic import (
    compare_locations,
    get_distinct_characters,
    get_random_episode,
    save_introductions,
)

logger = logging.getLogger("main")


def run(settings):
    client = RickAndMortyClientAPI(settings)

    episodes = client.get_all_episodes()  # fetched once, reused below
    print(f"Total episodes: {len(episodes)}")
    print(f"First: {episodes[0].code} - {episodes[0].name}")
    print(f"Last:  {episodes[-1].code} - {episodes[-1].name}")

    episode = get_random_episode(episodes, settings.min_characters)
    print(f"Random ({settings.min_characters}+ characters): {episode.code} - {episode.name} "
          f"({len(episode.character_urls)} characters)")

    characters = get_distinct_characters(client, episode, settings.characters_count)
    for character in characters:
        print(character)

    save_introductions(characters, settings.output_file)
    print(f"Introductions saved to {settings.output_file}")

    print(compare_locations(characters[0], characters[1]))


if __name__ == "__main__":
    settings = Settings()
    logging.basicConfig(level=settings.log_level, format="%(levelname)s %(name)s: %(message)s")
    try:
        run(settings)
    except (ApiError, LookupError, OSError) as error:
        logger.error(error)
        sys.exit(1)
