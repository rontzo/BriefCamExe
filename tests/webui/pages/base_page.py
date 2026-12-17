"""Base page object: the only place that talks to Selenium waits.

Rules for all pages:
- locators are class constants, tests never see them;
- every interaction goes through an explicit wait (no sleeps, no implicit wait);
- a timeout becomes a PageError that says what was awaited and where.
"""
from pathlib import Path

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from components.rick_and_morty.logger import logger


class PageError(AssertionError):
    """A page did not reach the expected state."""


class BasePage:
    def __init__(self, driver: WebDriver, timeout: int = 15):
        self.driver = driver
        self.timeout = timeout
        self._wait = WebDriverWait(driver, timeout)

    def open(self, url: str):
        logger.info(f"Opening {url}")
        self.driver.get(url)
        return self

    def take_screenshot(self, path) -> Path:
        """Save a screenshot of the current page to `path` (folders are created)."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not self.driver.save_screenshot(str(path)):
            raise PageError(f"Could not save a screenshot to {path} (url: {self.driver.current_url})")
        logger.info(f"Screenshot saved: {path}")
        return path

    def wait_until(self, condition, description: str):
        """Wait for `condition(driver)` to be truthy; raise PageError with context on timeout."""
        try:
            return self._wait.until(condition)
        except TimeoutException:
            logger.error(f"Timed out after {self.timeout}s waiting for {description} (url: {self.driver.current_url})")
            raise PageError(
                f"Timed out after {self.timeout}s waiting for {description} "
                f"(url: {self.driver.current_url})"
            ) from None

    def find_element_present(self, locator, description: str):
        return self.wait_until(EC.presence_of_element_located(locator), description)

    def find_element_visible(self, locator, description: str):
        return self.wait_until(EC.visibility_of_element_located(locator), description)
