"""Positive API tests: retrieving a character from the real API."""
import random

import pytest

from components.rick_and_morty.logger import logger
from tests.api.helpers.assertions import CharacterAssertions as check

pytestmark = [pytest.mark.api, pytest.mark.positive]  # run with: pytest -m api  or  pytest -m positive

MAX_CHARACTER_ID = 826  # the API has 826 characters (the negative test uses 999 as non-existing)


@pytest.fixture(scope="module")
def character_id():
    """A random existing character ID, chosen once for this module."""
    chosen = random.randint(1, MAX_CHARACTER_ID)
    logger.info(f"Random character id: {chosen}")
    return chosen


@pytest.fixture(scope="module")
def character_response(client, settings, character_id):
    """Fetch the random character once; returns (Character, status_code)."""
    character, status_code = client.get_character(f"{settings.api_url}/character/{character_id}")
    logger.info(f"Fetched id={character.id} name={character.name!r} status={character.status!r} location={character.location!r} (HTTP {status_code})")
    return character, status_code


@pytest.fixture(scope="module")
def character(character_response):
    """The Character part of the character_response, shared between the tests of this module."""
    character, _ = character_response
    return character


class TestCharacter:
    def test_status_code_is_200(self, character_response):
        _, status_code = character_response
        assert status_code == 200

    def test_returns_character_object(self, character):
        check.assert_is_character(character)

    def test_returns_the_requested_character(self, character, character_id):
        assert character.id == character_id, f"Expected id {character_id}, got {character.id}"

    @pytest.mark.parametrize("attribute", check.REQUIRED_ATTRIBUTES)
    def test_required_attribute_is_present_and_not_empty(self, character, attribute):
        check.assert_attribute_present(character, attribute)

    def test_attribute_types(self, character):
        check.assert_attribute_types(character)

    def test_status_is_a_valid_value(self, character):
        check.assert_valid_status(character)

    def test_image_url_looks_like_an_image_link(self, character):
        check.assert_valid_image_url(character)

    def test_character_is_fully_valid(self, character):
        check.assert_valid_character(character)
