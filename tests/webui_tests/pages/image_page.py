"""Page object for a bare image opened directly in the browser."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from .base_page import BasePage, PageError


class ImagePage(BasePage):
    # Dynamic XPath: Chrome wraps a directly opened image in <img src="<the url>">
    IMAGE_XPATH = "//img[@src='{src}']"

    def __init__(self, driver, timeout: int = 15):
        super().__init__(driver, timeout)
        self.image_url = None

    def open_image(self, image_url: str):
        self.image_url = image_url
        self.open(image_url)
        self.wait_until(EC.url_to_be(image_url), f"the browser to be at {image_url}")
        return self

    @property
    def image_locator(self):
        if self.image_url is None:
            raise PageError("No image opened yet: call open_image() first")
        return By.XPATH, self.IMAGE_XPATH.format(src=self.image_url)

    @property
    def current_url(self) -> str:
        return self.driver.current_url

    def is_image_displayed(self) -> bool:
        """True when the image element is visible on the page."""
        return self.find_element_present(self.image_locator, "the image element").is_displayed()

    def is_image_loaded(self) -> bool:
        """True when the image is decoded (a broken image has complete=true but naturalWidth=0).

        Waits up to the timeout, because the image may still be downloading.
        """
        img = self.find_element_present(self.image_locator, "the image element")
        try:
            self.wait_until(
                lambda d: d.execute_script("return arguments[0].complete && arguments[0].naturalWidth > 0;", img),
                "the image to load",
            )
        except PageError:
            return False
        return True
