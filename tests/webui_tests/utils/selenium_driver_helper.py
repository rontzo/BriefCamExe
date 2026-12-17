"""Selenium helpers for the web UI tests: the only module that imports Selenium.

Pages and fixtures talk to `SeleniumDriver`, never to Selenium directly.
Rules:
- every interaction goes through an explicit wait (no sleeps, no implicit wait);
- a timeout becomes a DriverError that says what was awaited and where.
"""
from pathlib import Path
from typing import Sequence

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from components.rick_and_morty.logger import logger

# Re-exported so pages and tests can build locators without importing Selenium
__all__ = ["By", "DriverError", "SeleniumDriver"]


class DriverError(AssertionError):
    """The browser did not reach the expected state (timeout, failed screenshot, ...)."""


class SeleniumDriver:
    # Selenium has no API for "image decoded"; a broken image is complete but has naturalWidth 0
    IMAGE_LOADED_JS = "return arguments[0].complete && arguments[0].naturalWidth > 0;"

    def __init__(self, driver: WebDriver, timeout: int = 15):
        self._driver = driver
        self.timeout = timeout
        self._wait = WebDriverWait(driver, timeout)

    @classmethod
    def start_chrome(cls, *, headless: bool, window_size: str, chrome_args: Sequence[str] = (),
                     chrome_binary: str = None, chromedriver_path: str = None,
                     page_load_timeout: int = 30, wait_timeout: int = 15) -> "SeleniumDriver":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
            options.add_argument(f"--window-size={window_size}")  # headless has no screen to maximize
        else:
            options.add_argument("--start-maximized")
        for arg in chrome_args:  # e.g. --no-sandbox --disable-dev-shm-usage inside Docker
            options.add_argument(arg)
        if chrome_binary:
            options.binary_location = chrome_binary
        # A fixed chromedriver (Docker image) is used as is; otherwise Selenium Manager fetches the matching one.
        service = Service(executable_path=chromedriver_path) if chromedriver_path else Service()
        driver = webdriver.Chrome(options=options, service=service)
        logger.info(f"Chrome started (headless={headless}, args={list(chrome_args)})")
        try:
            driver.set_page_load_timeout(page_load_timeout)
        except Exception:
            driver.quit()
            raise
        return cls(driver, wait_timeout)

    def quit(self):
        self._driver.quit()
        logger.info("Chrome closed")

    # ---- state -----------------------------------------------------------------------------
    @property
    def current_url(self) -> str:
        return self._driver.current_url

    @property
    def page_source(self) -> str:
        return self._driver.page_source

    # ---- actions ---------------------------------------------------------------------------
    def open(self, url: str):
        logger.info(f"Opening {url}")
        self._driver.get(url)

    def save_screenshot(self, path) -> Path:
        """Save a screenshot of the current page to `path` (folders are created)."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not self._driver.save_screenshot(str(path)):
            raise DriverError(f"Could not save a screenshot to {path} (url: {self.current_url})")
        logger.info(f"Screenshot saved: {path}")
        return path

    # ---- waits and finds-----------------------------------------------------------------------------
    def wait_until(self, condition, description: str):
        """Wait for `condition(driver)` to be truthy; raise DriverError with context on timeout."""
        try:
            return self._wait.until(condition)
        except TimeoutException:
            message = f"Timed out after {self.timeout}s waiting for {description} (url: {self.current_url})"
            logger.error(message)
            raise DriverError(message) from None

    def wait_for_url(self, url: str):
        return self.wait_until(EC.url_to_be(url), f"the browser to be at {url}")

    def find_element_present(self, locator, description: str):
        return self.wait_until(EC.presence_of_element_located(locator), description)

    def find_element_visible(self, locator, description: str):
        return self.wait_until(EC.visibility_of_element_located(locator), description)

    def wait_for_image_loaded(self, image_element, description: str = "the image to load"):
        """Wait until the image is decoded (a broken image has complete=true but naturalWidth=0)."""
        return self.wait_until(lambda d: d.execute_script(self.IMAGE_LOADED_JS, image_element), description)
