"""Page object for a bare image opened directly in the browser."""
from tests.webui_tests.utils import By, SeleniumDriver

from .base_page import BasePage, PageError


class ImagePage(BasePage):
    # Dynamic XPath: Chrome wraps a directly opened image in <img src="<the url>">
    IMAGE_XPATH = "//img[@src='{src}']"

    def __init__(self, driver: SeleniumDriver):
        super().__init__(driver)
        self.image_url = None

    def open_image(self, image_url: str):
        self.image_url = image_url
        self.open(image_url)
        self.driver.wait_for_url(image_url)
        return self

    @property
    def image_locator(self):
        if self.image_url is None:
            raise PageError("No image opened yet: call open_image() first")
        return By.XPATH, self.IMAGE_XPATH.format(src=self.image_url)

    @property
    def current_url(self) -> str:
        return self.driver.current_url

    @property
    def _image(self):
        """The <img> element (waits until it is present in the DOM)."""
        return self.find_element_present(self.image_locator, "the image element")

    def wait_until_image_displayed(self):
        """Wait until the image element is visible; raise PageError (what was awaited, and the URL) on timeout."""
        self.find_element_visible(self.image_locator, f"the image to be visible ({self.image_url})")
        return self

    def wait_until_image_loaded(self):
        """Wait until the image is decoded (a broken image has complete=true but naturalWidth=0).

        Waits up to the timeout, because the image may still be downloading. Raises PageError on timeout.
        """
        self.driver.wait_for_image_loaded(self._image, f"the image to load ({self.image_url})")
        return self
