"""Fixtures for the web UI tests (Selenium + Chrome)."""
from datetime import datetime

import pytest

from components.rick_and_morty.logger import logger
from tests.webui_tests.config import WebUiSettings
from tests.webui_tests.pages.image_page import ImagePage
from tests.webui_tests.utils import SeleniumDriver


@pytest.fixture(scope="session")
def ui_settings():
    return WebUiSettings()


@pytest.fixture
def driver(request, ui_settings):
    drv = SeleniumDriver.start_chrome(
        headless=ui_settings.headless,
        window_size=ui_settings.window_size,
        chrome_args=ui_settings.chrome_args,
        chrome_binary=ui_settings.chrome_binary,
        chromedriver_path=ui_settings.chromedriver_path,
        page_load_timeout=ui_settings.page_load_timeout,
        wait_timeout=ui_settings.wait_timeout,
    )
    try:
        yield drv
        try:
            _save_artifacts_if_failed(request, drv, ui_settings)
        except Exception as error:  # a dead browser must not hide the real test failure
            logger.warning(f"Could not save failure artifacts: {error}")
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
    logger.error(f"Test failed, saving artifacts to {folder / name}.*")
    drv.save_screenshot(folder / f"{name}.png")
    (folder / f"{name}.html").write_text(drv.page_source, encoding="utf-8")
    (folder / f"{name}.url.txt").write_text(drv.current_url, encoding="utf-8")


@pytest.fixture
def image_page(driver):
    return ImagePage(driver)
