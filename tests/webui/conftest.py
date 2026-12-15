"""Fixtures for the web UI tests (Selenium + Chrome)."""
import warnings
from datetime import datetime

import pytest
from selenium import webdriver

from tests.webui.config import WebUiSettings
from tests.webui.pages.image_page import ImagePage


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Keep each phase's report on the test item so fixtures can see if the test failed."""
    report = (yield).get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(scope="session")
def ui_settings():
    return WebUiSettings()


@pytest.fixture
def driver(request, ui_settings):
    options = webdriver.ChromeOptions()
    if ui_settings.headless:
        options.add_argument("--headless=new")
        options.add_argument(f"--window-size={ui_settings.window_size}")  # headless has no screen to maximize
    else:
        options.add_argument("--start-maximized")
    drv = webdriver.Chrome(options=options)  # Selenium Manager fetches the matching chromedriver
    try:
        drv.set_page_load_timeout(ui_settings.page_load_timeout)
        yield drv
        try:
            _save_artifacts_if_failed(request, drv, ui_settings)
        except Exception as error:  # a dead browser must not hide the real test failure
            warnings.warn(f"Could not save failure artifacts: {error}")
    finally:
        drv.quit()  # always release the browser and chromedriver, whether the test passed, failed or errored


def _save_artifacts_if_failed(request, drv, ui_settings):
    """On failure keep a screenshot, the page source and the URL for diagnosis."""
    report = getattr(request.node, "rep_call", None)
    if report is None or not report.failed:
        return
    folder = ui_settings.artifacts_dir
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{request.node.name}_{datetime.now():%Y%m%d_%H%M%S}"
    drv.save_screenshot(str(folder / f"{name}.png"))
    (folder / f"{name}.html").write_text(drv.page_source, encoding="utf-8")
    (folder / f"{name}.url.txt").write_text(drv.current_url, encoding="utf-8")


@pytest.fixture
def image_page(driver, ui_settings):
    return ImagePage(driver, ui_settings.wait_timeout)
