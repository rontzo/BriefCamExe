# BriefCamExe

Rick and Morty API automation.

## Run

    pip install -r requirements.txt
    python main.py

## Structure

- `rickandmorty/config.py` - `Settings` (all configurable parameters and defaults)
- `rickandmorty/models.py` - `Character`, `Episode`
- `rickandmorty/api_helper.py` - API communication only (`RickAndMortyClientAPI`, `ApiError`)
- `rickandmorty/logic.py` - business logic (select episode/characters, save introductions, compare locations)
- `main.py` - runs the flow, prints results, handles errors

Parameters are changed in `Settings` (for example `Settings(min_characters=20, retries=5)`).
