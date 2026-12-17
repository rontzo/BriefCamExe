"""Web UI test settings. Change the defaults here, or pass other values to WebUiSettings(...).

Every parameter can also be set by the environment variable in [brackets] (for example HEADLESS=true).
Precedence: environment variable > argument passed to WebUiSettings(...) > default below.
"""
from components.rick_and_morty import Settings
from components.rick_and_morty.config import env_bool, env_float, env_int, env_path, env_str


class WebUiSettings:
    def __init__(
        self,
        base_url=None,                  # [BASE_URL] default: same base URL as the API tests
        output_dir=None,                # [OUTPUT_DIR] default: same output folder as the logs
        headless=False,                 # [HEADLESS] True: no browser window (for CI / Docker)
        wait_timeout=15,                # [WAIT_TIMEOUT] seconds, for every explicit wait
        page_load_timeout=30,           # [PAGE_LOAD_TIMEOUT] seconds, for a page to load
        window_size="1920,1080",        # [WINDOW_SIZE] used only when headless (a window is maximized)
        max_character_id=826,           # [MAX_CHARACTER_ID] the API has 826 characters
        artifacts_dir=None,             # [ARTIFACTS_DIR] failed tests: screenshot, page source, URL; default <output_dir>/failures
        screenshots_dir=None,           # [SCREENSHOTS_DIR] screenshots taken by the test steps; default <output_dir>/screenshots
        chrome_binary=None,             # [CHROME_BINARY] path of the Chrome/Chromium executable; default: found automatically
        chromedriver_path=None,         # [CHROMEDRIVER_PATH] path of chromedriver; default: Selenium Manager downloads it
        chrome_args="",                 # [CHROME_ARGS] extra Chrome switches, space separated (e.g. "--no-sandbox")
    ):
        api_settings = Settings()
        self.base_url = env_str("BASE_URL", base_url or api_settings.base_url)
        self.headless = env_bool("HEADLESS", headless)
        self.wait_timeout = env_float("WAIT_TIMEOUT", wait_timeout)
        self.page_load_timeout = env_float("PAGE_LOAD_TIMEOUT", page_load_timeout)
        self.window_size = env_str("WINDOW_SIZE", window_size)
        self.max_character_id = env_int("MAX_CHARACTER_ID", max_character_id)
        self.output_dir = env_path("OUTPUT_DIR", output_dir) or api_settings.output_dir
        self.artifacts_dir = env_path("ARTIFACTS_DIR", artifacts_dir) or self.output_dir / "failures"
        self.screenshots_dir = env_path("SCREENSHOTS_DIR", screenshots_dir) or self.output_dir / "screenshots"
        self.chrome_binary = env_str("CHROME_BINARY", chrome_binary)
        self.chromedriver_path = env_str("CHROMEDRIVER_PATH", chromedriver_path)
        self.chrome_args = env_str("CHROME_ARGS", chrome_args).split()
