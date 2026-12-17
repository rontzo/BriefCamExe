"""Fixtures for the web UI tests (Selenium + Chrome)."""
from datetime import datetime

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from components.rick_and_morty.logger import logger
from tests.webui_tests.config import WebUiSettings
from tests.webui_tests.pages.image_page import ImagePage
from tests.webui_tests.utils import save_screenshot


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
    for arg in ui_settings.chrome_args:  # e.g. --no-sandbox --disable-dev-shm-usage inside Docker
        options.add_argument(arg)
    if ui_settings.chrome_binary:
        options.binary_location = ui_settings.chrome_binary
    # A fixed chromedriver (Docker image) is used as is; otherwise Selenium Manager fetches the matching one.
    service = Service(executable_path=ui_settings.chromedriver_path) if ui_settings.chromedriver_path else Service()
    drv = webdriver.Chrome(options=options, service=service)
    logger.info(f"Chrome started (headless={ui_settings.headless}, args={ui_settings.chrome_args})")
    try:
        drv.set_page_load_timeout(ui_settings.page_load_timeout)
        yield drv
        try:
            _save_artifacts_if_failed(request, drv, ui_settings)
        except Exception as error:  # a dead browser must not hide the real test failure
            logger.warning(f"Could not save failure artifacts: {error}")
    finally:
        drv.quit()
        logger.info("Chrome closed")  # always release the browser and chromedriver, whether the test passed, failed or errored


def _save_artifacts_if_failed(request, drv, ui_settings):
    """On failure keep a screenshot, the page source and the URL for diagnosis."""
    report = getattr(request.node, "rep_call", None)
    if report is None or not report.failed:
        return
    folder = ui_settings.artifacts_dir
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{request.node.name}_{datetime.now():%Y%m%d_%H%M%S}"
    logger.error(f"Test failed, saving artifacts to {folder / name}.*")
    save_screenshot(drv, folder / f"{name}.png")
    (folder / f"{name}.html").write_text(drv.page_source, encoding="utf-8")
    (folder / f"{name}.url.txt").write_text(drv.current_url, encoding="utf-8")


@pytest.fixture
def image_page(driver, ui_settings):
    return ImagePage(driver, ui_settings.wait_timeout)
