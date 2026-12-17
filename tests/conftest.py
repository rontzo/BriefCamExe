"""Shared fixtures for all tests."""
import platform
import shutil
import time

import pytest

from components.rick_and_morty import MainSettings, RickAndMortyClientAPI
from components.rick_and_morty.logger import add_file_handler, logger, remove_handler
from reporting.report_data_collector import ReportPlugin, log_file_name


KNOWN_MARKERS = ("api", "webui", "positive", "negative", "compare_locations")


def clean_output_dir(output_dir):
    """Delete everything inside the output folder (the folder itself stays: it may be a Docker mount point)."""
    if not output_dir.is_dir():
        return
    for item in output_dir.iterdir():
        if item.is_dir() and not item.is_symlink():
            shutil.rmtree(item, ignore_errors=True)
        else:
            item.unlink(missing_ok=True)


def pytest_configure(config):
    """Start each run with an empty output folder, then write output/report/report.html at the end."""
    settings = MainSettings()
    if not hasattr(config, "workerinput"):  # with pytest-xdist only the main process cleans, not each worker
        clean_output_dir(settings.output_dir)
    config.pluginmanager.register(ReportPlugin(settings), "test-run-report")


def failure_reason(report):
    """One-line reason of a failed report, for example: AssertionError: Expected id 1, got 2."""
    crash = getattr(report.longrepr, "reprcrash", None)
    message = crash.message if crash is not None else str(report.longrepr)
    return " ".join(message.split())[:300]


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Keep each phase's report on the test item, and log how each phase ended (and why it failed)."""
    report = (yield).get_result()
    setattr(item, f"rep_{report.when}", report)
    if report.passed:
        logger.info(f"{report.when.upper():8} passed in {report.duration:.2f}s")
    elif report.skipped:
        reason = report.longrepr[2] if isinstance(report.longrepr, tuple) else report.longrepr
        logger.warning(f"{report.when.upper():8} skipped: {reason}")
    else:
        logger.error(f"{report.when.upper():8} FAILED in {report.duration:.2f}s: {failure_reason(report)}\n{report.longreprtext}")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    """Write the log of every test to output/logs/TEST_NAME.log (overwritten on each run).

    A hook, not a fixture, so the log also covers module/session fixtures that run before the test
    (for example the API call that fetches the character) and the teardown.
    """
    settings = MainSettings()
    handler = add_file_handler(settings.logs_dir / log_file_name(item.name), settings)
    started = time.perf_counter()
    markers = ", ".join(sorted(m.name for m in item.iter_markers() if m.name in KNOWN_MARKERS)) or "-"
    logger.info("=" * 70)
    logger.info(f"START {item.nodeid}")
    logger.info(f"markers: {markers} | python {platform.python_version()} | {platform.platform()}")
    logger.info(f"base_url={settings.base_url} timeout={settings.timeout}s retries={settings.retries}")
    try:
        yield
    finally:
        phases = [getattr(item, f"rep_{p}", None) for p in ("setup", "call", "teardown")]
        failed = [r for r in phases if r is not None and r.failed]
        call = phases[1]
        outcome = "ERROR" if failed and failed[0].when != "call" else "NOT RUN" if call is None else call.outcome.upper()
        reason = f" - {failure_reason(failed[0])}" if failed else ""
        logger.info(f"END {item.name}: {outcome} in {time.perf_counter() - started:.2f}s{reason}")
        logger.info("=" * 70)
        remove_handler(handler)

# Show detailed assertion introspection for asserts inside the helper module too.
pytest.register_assert_rewrite("helpers.assertions")



@pytest.fixture(scope="session")
def settings():
    # Fewer retries and short backoff: a broken network should fail fast in tests.
    return MainSettings(retries=1, backoff_factor=0.1, timeout=10)


@pytest.fixture(scope="session")
def client(settings):
    """One API client shared by the whole test session."""
    return RickAndMortyClientAPI(settings)
