"""API test: compare_locations() on real characters with the same / different location."""
import pytest

from components.rick_and_morty.logic import compare_locations
from helpers.assertions import Assertions as check

pytestmark = [pytest.mark.api, pytest.mark.compare_locations]  # run with: pytest -m api  or  pytest -m compare_locations

# Pairs of character IDs (checked against the API):
# 1 Rick Sanchez, 2 Morty Smith - Citadel of Ricks
# 3 Summer Smith, 4 Beth Smith  - Earth (Replacement Dimension)

LOCATION_COMPARISON_CASES = [
    (1, 2, True),   # ids of chars that have same location and expected results
    (1, 3, False),  # ids of chars that have different location and expected results
]


def get_characters(client, settings, id1, id2):
    """Fetch the two characters from the API."""
    character1, _ = client.get_character(f"{settings.api_url}/character/{id1}")
    character2, _ = client.get_character(f"{settings.api_url}/character/{id2}")
    return character1, character2


def test_compare_locations(client, settings):
    for id1, id2, expected in LOCATION_COMPARISON_CASES:
        character1, character2 = get_characters(client, settings, id1, id2)
        check.assert_equal(compare_locations(character1, character2), expected, f"compare {id1} and {id2}")
