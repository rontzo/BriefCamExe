"""Negative API test: requesting a character that does not exist."""
import pytest

from components.rick_and_morty.logger import logger
from tests.api_tests.helpers.assertions import CharacterAssertions as check

pytestmark = [pytest.mark.api, pytest.mark.negative]  # run with: pytest -m api  or  pytest -m negative

UNKNOWN_CHARACTER_ID = 999


def test_get_non_existent_character(client, settings):
    logger.info(f"Step 1: request a nonexistent character (id {UNKNOWN_CHARACTER_ID})")
    character, status_code = client.get_character(f"{settings.api_url}/character/{UNKNOWN_CHARACTER_ID}")
    logger.info(f"Response: HTTP {status_code}, character={character!r}")

    logger.info("Step 2: an empty character is returned")
    check.assert_non_valid_character(character)

    logger.info("Step 3: status code is 404")
    assert status_code == 404, f"Expected HTTP 404, got {status_code}"
