"""Negative API tests: requesting a character that does not exist."""
import pytest

from tests.api.helpers.assertions import CharacterAssertions as check

pytestmark = [pytest.mark.api, pytest.mark.negative]  # run with: pytest -m api  or  pytest -m negative

UNKNOWN_CHARACTER_ID = 999


@pytest.fixture(scope="module")
def fake_character_url(settings):
    return f"{settings.api_url}/character/{UNKNOWN_CHARACTER_ID}"


@pytest.fixture(scope="module")
def character_response(client, fake_character_url):
    """Request the nonexistent character once; returns (Character, status_code)."""
    return client.get_character(fake_character_url)


class TestNonExistentCharacter:
    def test_returns_empty_character(self, character_response):
        character, _ = character_response
        check.assert_non_valid_character(character)

    def test_status_code_is_404(self, character_response):
        _, status_code = character_response
        assert status_code == 404
