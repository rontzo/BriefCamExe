import logging

from rickandmorty import RickAndMortyClient

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

if __name__ == "__main__":
    episodes = RickAndMortyClient().get_all_episodes()
    print(f"Total episodes: {len(episodes)}")
    print(f"First: {episodes[0]['episode']} - {episodes[0]['name']}")
    print(f"Last:  {episodes[-1]['episode']} - {episodes[-1]['name']}")
