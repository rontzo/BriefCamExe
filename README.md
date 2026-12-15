# BriefCamExe

Rick and Morty API automation.

## Run

    pip install -r requirements.txt
    python main.py

## Structure

- `rick_and_morty_component` - `Settings` (all configurable parameters and defaults)
- `rick_and_morty_component` - `Character`, `Episode`
- `rick_and_morty_component` - API communication only (`RickAndMortyClientAPI`, `ApiError`)
- `rick_and_morty_component` - business logic (select episode/characters, save introductions, compare locations)
- `main.py` - runs the flow, prints results, handles errors

Parameters are changed in `Settings` (for example `Settings(min_characters=20, retries=5)`).
