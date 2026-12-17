"""Web UI test: get a random character image URL from the API, open it in the browser, verify it loaded."""
import random

import pytest

from components.rick_and_morty.logger import logger
from tests.webui_tests.utils import screenshot_file_name

pytestmark = [pytest.mark.webui]


class TestCharacterImage:
    @pytest.fixture(autouse=True)
    def _setup(self, client, settings, ui_settings, image_page):
        """Make the fixtures available to the step methods as attributes."""
        self.client = client
        self.settings = settings
        self.ui_settings = ui_settings
        self.image_page = image_page

    def test_character_image_flow(self):
        character = self.retrieve_image_url()
        self.navigate_to_image(character.image_url)
        self.verify_image_displayed_and_loaded(character.image_url)
        self.capture_screenshot(character)

    def retrieve_image_url(self):
        """Retrieve the image URL of a random character (API client, no browser needed)."""
        character_id = random.randint(1, self.ui_settings.max_character_id)
        character, _ = self.client.get_character(f"{self.settings.api_url}/character/{character_id}")
        logger.info(f"Character {character_id} ({character.name}) image URL: {character.image_url}")

        assert character.id == character_id
        expected_url = f"{self.ui_settings.base_url}/api/character/avatar/{character_id}.jpeg"
        assert character.image_url == expected_url, character.image_url
        return character

    def navigate_to_image(self, image_url):
        """Navigate to the character image using the browser."""
        self.image_page.open_image(image_url)

        assert self.image_page.current_url == image_url

    def verify_image_displayed_and_loaded(self, image_url):
        """Verify that the image is displayed and successfully loaded."""
        assert self.image_page.is_image_displayed(), f"Image is not displayed: {image_url}"
        assert self.image_page.is_image_loaded(), f"Image failed to load: {image_url}"

    def capture_screenshot(self, character):
        """Capture a screenshot, saved as CHARACTER_NAME-ID-TIMESTAMP.png."""
        file_name = screenshot_file_name(character.name, character.id)
        saved_path = self.image_page.take_screenshot(self.ui_settings.screenshots_dir / file_name)

        assert saved_path.is_file() and saved_path.stat().st_size > 0, f"Screenshot was not saved: {saved_path}"
