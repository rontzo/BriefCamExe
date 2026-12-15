"""Web UI test settings. Change the defaults here, or pass other values to WebUiSettings(...)."""
from pathlib import Path

from rick_and_morty_component import Settings


class WebUiSettings:
    def __init__(
        self,
        base_url=Settings().base_url,   # same base URL as the API tests
        output_dir=Settings().output_dir,  # same output folder as the logs
        headless=False,                 # True: no browser window (for CI)
        wait_timeout=15,                # seconds, for every explicit wait
        page_load_timeout=30,           # seconds, for a page to load
        window_size="1920,1080",        # used only when headless (a window is maximized)
        max_character_id=826,           # the API has 826 characters
        artifacts_dir=None,             # failed tests: screenshot, page source, URL; default <output_dir>/failures
        screenshots_dir=None,           # screenshots taken by the test steps; default <output_dir>/screenshots
    ):
        self.base_url = base_url
        self.headless = headless
        self.wait_timeout = wait_timeout
        self.page_load_timeout = page_load_timeout
        self.window_size = window_size
        self.max_character_id = max_character_id
        self.output_dir = Path(output_dir)
        self.artifacts_dir = Path(artifacts_dir) if artifacts_dir else self.output_dir / "failures"
        self.screenshots_dir = Path(screenshots_dir) if screenshots_dir else self.output_dir / "screenshots"
