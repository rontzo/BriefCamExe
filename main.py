import logging

from rickandmorty import RickAndMortyClientAPI
from rickandmorty.logic import compare_locations, get_distinct_characters, save_introductions

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


if __name__ == "__main__":
    client = RickAndMortyClientAPI()
    episodes = client.get_all_episodes()
    print(f"Total episodes: {len(episodes)}")
    print(f"First: {episodes[0]['episode']} - {episodes[0]['name']}")
    print(f"Last:  {episodes[-1]['episode']} - {episodes[-1]['name']}")

    random_episode = client.get_random_episode(min_characters=30)
    print(f"Random (30+ characters): {random_episode['episode']} - {random_episode['name']} "
          f"({len(random_episode['characters'])} characters)")

    characters = get_distinct_characters(client, random_episode, count=2)
    for character in characters:
        print(character)

    save_introductions(characters, "characters_introduction.txt")
    print("Introductions saved to characters_introduction.txt")

    print(compare_locations(characters[0], characters[1]))
