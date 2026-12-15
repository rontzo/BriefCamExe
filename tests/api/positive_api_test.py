"""Positive API tests: retrieving a character from the real API."""
import pytest

from tests.helpers.assertions import CharacterAssertions as check

pytestmark = pytest.mark.api  # run only these with: pytest -m api

KNOWN_CHARACTER_ID = 1
KNOWN_CHARACTER_NAME = "Rick Sanchez"

@pytest.fixture(scope="module")
def known_character_url(settings):
    return f"{settings.base_url}/character/{KNOWN_CHARACTER_ID}"


@pytest.fixture(scope="module")
def character_response(client, known_character_url):
    """Fetch the known character once; returns (Character, status_code)."""
    return client.get_character(known_character_url)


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

    def test_returns_the_requested_character(self, character):
        check.assert_is_character_with(character, KNOWN_CHARACTER_ID, KNOWN_CHARACTER_NAME)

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
