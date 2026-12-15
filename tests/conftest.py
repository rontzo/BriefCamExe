"""Shared fixtures for all tests."""
import pytest

# Show detailed assertion introspection for asserts inside the helper module too.
pytest.register_assert_rewrite("tests.helpers.assertions")

from rickandmorty.api_helper import RickAndMortyClientAPI
from rickandmorty.config import Settings

@pytest.fixture(scope="session")
def settings():
    # Fewer retries and short backoff: a broken network should fail fast in tests.
    return Settings(retries=1, backoff_factor=0.1, timeout=10)


@pytest.fixture(scope="session")
def client(settings):
    """One API client shared by the whole test session."""
    return RickAndMortyClientAPI(settings)
