"""Base page object. Pages never touch Selenium: everything goes through SeleniumDriver.

Rules for all pages:
- locators are class constants, tests never see them;
- a timeout becomes a PageError that says what was awaited and where.
"""
from pathlib import Path

from tests.webui_tests.utils import DriverError, SeleniumDriver

PageError = DriverError  # a page did not reach the expected state


class BasePage:
    def __init__(self, driver: SeleniumDriver):
        self.driver = driver

    def open(self, url: str):
        self.driver.open(url)
        return self

    def take_screenshot(self, path) -> Path:
        """Save a screenshot of the current page to `path` (folders are created)."""
        return self.driver.save_screenshot(path)

    def wait_until(self, condition, description: str):
        return self.driver.wait_until(condition, description)

    def find_element_present(self, locator, description: str):
        return self.driver.find_element_present(locator, description)

    def find_element_visible(self, locator, description: str):
        return self.driver.find_element_visible(locator, description)
