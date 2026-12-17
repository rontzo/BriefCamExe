"""API tests: compare_locations() on real characters with the same / different location."""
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


class TestCompareLocations:
    @pytest.mark.parametrize("id1, id2", SAME_LOCATION_PAIRS)
    def test_characters_with_same_location(self, client, settings, id1, id2):
        character1, character2 = get_characters(client, settings, id1, id2)

        assert compare_locations(character1, character2) is True

    @pytest.mark.parametrize("id1, id2", DIFFERENT_LOCATION_PAIRS)
    def test_characters_with_different_locations(self, client, settings, id1, id2):
        character1, character2 = get_characters(client, settings, id1, id2)

        assert compare_locations(character1, character2) is False
