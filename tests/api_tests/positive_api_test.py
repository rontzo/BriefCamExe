"""Positive API test: retrieving a character from the real API."""
import random
import pytest

from components.rick_and_morty import Character
from components.rick_and_morty.logger import logger
from helpers.assertions import Assertions as check

pytestmark = [pytest.mark.api, pytest.mark.positive]  # run with: pytest -m api  or  pytest -m positive

MAX_CHARACTER_ID = 826  # the API has 826 characters (the negative test uses 999 as non-existing)

REQUIRED_ATTRIBUTES = (Character.ID, Character.NAME, Character.STATUS,
                       Character.SPECIES, Character.LOCATION, Character.IMAGE_URL)
STRING_ATTRIBUTES = [Character.NAME, Character.STATUS, Character.SPECIES, Character.LOCATION, Character.IMAGE_URL]
IMAGE_EXTENSIONS = (".jpeg", ".jpg", ".png")
IMAGE_URL_PREFIX = "https://"
HTTP_OK = 200


def assert_has_required_attributes(character):
    for attribute in REQUIRED_ATTRIBUTES:
        check.assert_attribute_present(character, attribute)


def assert_attribute_types(character):
    check.assert_attribute_type(character, Character.ID, int)
    for attribute in STRING_ATTRIBUTES:
        check.assert_attribute_type(character, attribute, str)


def assert_valid_status(character):
    check.assert_in(character.status, Character.VALID_STATUSES, Character.STATUS)


def assert_valid_image_url(character):
    check.assert_starts_with(character.image_url, IMAGE_URL_PREFIX, Character.IMAGE_URL)
    check.assert_ends_with(character.image_url, IMAGE_EXTENSIONS, Character.IMAGE_URL)


def assert_valid_character(character):
    """Run every character check at once."""
    check.assert_is_instance(character, Character)
    assert_has_required_attributes(character)
    assert_attribute_types(character)
    assert_valid_status(character)
    assert_valid_image_url(character)


def test_get_random_character(client, settings):
    logger.info("Step 1: choose a random existing character id")
    character_id = random.randint(1, MAX_CHARACTER_ID)
    logger.info(f"Random character id: {character_id}")

    logger.info("Step 2: fetch the character")
    character, status_code = client.get_character(settings.character_url(character_id))
    logger.info(f"Fetched id={character.id} name={character.name!r} status={character.status!r} location={character.location!r} (HTTP {status_code})")

    logger.info("Step 3: status code is 200")
    check.assert_equal(status_code, HTTP_OK, "HTTP status")

    logger.info("Step 4: response is a Character object")
    check.assert_is_instance(character, Character)

    logger.info("Step 5: the requested character is returned")
    check.assert_equal(character.id, character_id, "character id")

    logger.info("Step 6: required attributes are present and not empty")
    assert_has_required_attributes(character)

    logger.info("Step 7: attribute types are correct")
    assert_attribute_types(character)

    logger.info("Step 8: status is a valid value")
    assert_valid_status(character)

    logger.info("Step 9: image URL looks like an image link")
    assert_valid_image_url(character)

    logger.info("Step 10: character is fully valid")
    assert_valid_character(character)
