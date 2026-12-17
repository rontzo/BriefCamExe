"""Small helpers for the web UI tests."""
import re
from datetime import datetime
from pathlib import Path

from selenium.webdriver.remote.webdriver import WebDriver

from components.rick_and_morty.logger import logger


class ScreenshotError(RuntimeError):
    """The driver could not save a screenshot."""


def screenshot_file_name(character_name: str, character_id: int, now: datetime = None) -> str:
    """CHARACTER_NAME-ID-TIMESTAMP.png, for example Rick_Sanchez-1-20261215_174530.png

    Characters in the name that are not safe in a file name are replaced by '_'.
    """
    safe_name = re.sub(r"[^\w]+", "_", character_name.strip()).strip("_")
    timestamp = (now or datetime.now()).strftime("%Y%m%d_%H%M%S")
    return f"{safe_name}-{character_id}-{timestamp}.png"


def save_screenshot(driver: WebDriver, path) -> Path:
    """Save a screenshot of the current page to `path` (folders are created)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not driver.save_screenshot(str(path)):
        raise ScreenshotError(f"Could not save a screenshot to {path} (url: {driver.current_url})")
    logger.info(f"Screenshot saved: {path}")
    return path
