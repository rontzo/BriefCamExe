"""Shared fixtures for all tests."""
import pytest

from rick_and_morty_component import Settings, RickAndMortyClientAPI
from rick_and_morty_component.logger import add_file_handler, logger, remove_handler
from reporting.reporting import ReportPlugin, log_file_name


def pytest_configure(config):
    """Write output/report/report.html with every test that ran and its status."""
    config.pluginmanager.register(ReportPlugin(Settings()), "test-run-report")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Keep each phase's report on the test item so fixtures can see if the test failed."""
    report = (yield).get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(autouse=True)
def test_log(request, settings):
    """Write the log of every test to output/logs/TEST_NAME.log (the file is overwritten on each run)."""
    handler = add_file_handler(settings.logs_dir / log_file_name(request.node.name), settings)
    logger.info(f"START {request.node.nodeid}")
    try:
        yield
    finally:
        report = getattr(request.node, "rep_call", None)
        outcome = "NOT RUN" if report is None else report.outcome.upper()
        logger.info(f"END {request.node.name}: {outcome}")
        remove_handler(handler)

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
