"""Shared fixtures for all tests."""
import pytest

from rick_and_morty_component import Settings, RickAndMortyClientAPI

# Show detailed assertion introspection for asserts inside the helper module too.
pytest.register_assert_rewrite("tests.helpers.assertions")



@pytest.fixture(scope="session")
def settings():
    # Fewer retries and short backoff: a broken network should fail fast in tests.
    return Settings(retries=1, backoff_factor=0.1, timeout=10)


@pytest.fixture(scope="session")
def client(settings):
    """One API client shared by the whole test session."""
    return RickAndMortyClientAPI(settings)
