"""Negative API test: requesting a character that does not exist."""
import pytest

from components.rick_and_morty import Character
from components.rick_and_morty.api_helper import EMPTY_CHARACTER_DATA
from components.rick_and_morty.logger import logger
from helpers.assertions import Assertions as check

pytestmark = [pytest.mark.api, pytest.mark.negative]  # run with: pytest -m api  or  pytest -m negative

UNKNOWN_CHARACTER_ID = 999

CHARACTER_ATTRIBUTES = ("id", "name", "status", "species", "location", "image_url")


def assert_non_valid_character(character):
    """Validate the empty Character returned when the API says 'not found' (404)."""
    check.assert_is_instance(character, Character)
    expected = Character.from_dict(EMPTY_CHARACTER_DATA)  # single definition of "empty"
    for attribute in CHARACTER_ATTRIBUTES:
        check.assert_equal(getattr(character, attribute), getattr(expected, attribute), attribute)


def test_get_non_existent_character(client, settings):
    logger.info(f"Step 1: request a nonexistent character (id {UNKNOWN_CHARACTER_ID})")
    character, status_code = client.get_character(f"{settings.api_url}/character/{UNKNOWN_CHARACTER_ID}")
    logger.info(f"Response: HTTP {status_code}, character={character!r}")

    logger.info("Step 2: an empty character is returned")
    assert_non_valid_character(character)

    logger.info("Step 3: status code is 404")
    check.assert_equal(status_code, 404, "HTTP status")
