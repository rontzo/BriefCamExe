"""API test: compare_locations() on real characters with the same / different location."""
import pytest

from components.rick_and_morty.logic import compare_locations

pytestmark = [pytest.mark.api, pytest.mark.compare_locations]  # run with: pytest -m api  or  pytest -m compare_locations

# Pairs of character IDs (checked against the API):
# 1 Rick Sanchez, 2 Morty Smith - Citadel of Ricks
# 3 Summer Smith, 4 Beth Smith  - Earth (Replacement Dimension)

SAME_LOCATION_PAIRS = [(1, 2)]
DIFFERENT_LOCATION_PAIRS = [(1, 3)]


def get_characters(client, settings, id1, id2):
    """Fetch the two characters from the API."""
    character1, _ = client.get_character(f"{settings.api_url}/character/{id1}")
    character2, _ = client.get_character(f"{settings.api_url}/character/{id2}")
    return character1, character2


def test_compare_locations(client, settings):
    for id1, id2 in SAME_LOCATION_PAIRS:
        # Step 1: characters with the same location
        character1, character2 = get_characters(client, settings, id1, id2)
        assert compare_locations(character1, character2) is True, f"{id1} and {id2} should share a location"

    for id1, id2 in DIFFERENT_LOCATION_PAIRS:
        # Step 2: characters with different locations
        character1, character2 = get_characters(client, settings, id1, id2)
        assert compare_locations(character1, character2) is False, f"{id1} and {id2} should differ in location"
