"""Negative API tests: requesting a character that does not exist."""
import pytest

from tests.helpers.assertions import CharacterAssertions as check

pytestmark = pytest.mark.api  # run only these with: pytest -m api

UNKNOWN_CHARACTER_ID = 999


@pytest.fixture(scope="module")
def fake_character_url(settings):
    return f"{settings.base_url}/character/{UNKNOWN_CHARACTER_ID}"


@pytest.fixture(scope="module")
def result(client, fake_character_url):
    """Request the nonexistent character once; returns (Character, status_code)."""
    return client.get_character(fake_character_url)


class TestNonExistentCharacter:
    def test_returns_empty_character(self, result):
        character, _ = result
        check.assert_non_valid_character(character)

    def test_status_code_is_404(self, result):
        _, status_code = result
        assert status_code == 404
