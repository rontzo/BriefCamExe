"""Positive API test: retrieving a character from the real API."""
import random

import pytest

from components.rick_and_morty.logger import logger
from tests.api.helpers.assertions import CharacterAssertions as check

pytestmark = [pytest.mark.api, pytest.mark.positive]  # run with: pytest -m api  or  pytest -m positive

MAX_CHARACTER_ID = 826  # the API has 826 characters (the negative test uses 999 as non-existing)


def test_get_random_character(client, settings):
    """Single test; every check is a logged step, executed in order."""
    logger.info("Step 1: choose a random existing character id")
    character_id = random.randint(1, MAX_CHARACTER_ID)
    logger.info(f"Random character id: {character_id}")

    logger.info("Step 2: fetch the character")
    character, status_code = client.get_character(f"{settings.api_url}/character/{character_id}")
    logger.info(f"Fetched id={character.id} name={character.name!r} status={character.status!r} location={character.location!r} (HTTP {status_code})")

    logger.info("Step 3: status code is 200")
    assert status_code == 200, f"Expected HTTP 200, got {status_code}"

    logger.info("Step 4: response is a Character object")
    check.assert_is_character(character)

    logger.info("Step 5: the requested character is returned")
    assert character.id == character_id, f"Expected id {character_id}, got {character.id}"

    logger.info("Step 6: required attributes are present and not empty")
    for attribute in check.REQUIRED_ATTRIBUTES:
        check.assert_attribute_present(character, attribute)

    logger.info("Step 7: attribute types are correct")
    check.assert_attribute_types(character)

    logger.info("Step 8: status is a valid value")
    check.assert_valid_status(character)

    logger.info("Step 9: image URL looks like an image link")
    check.assert_valid_image_url(character)

    logger.info("Step 10: character is fully valid")
    check.assert_valid_character(character)
